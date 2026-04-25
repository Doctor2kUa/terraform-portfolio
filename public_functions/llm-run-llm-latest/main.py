import asyncio
import base64
import json
import re
from copy import deepcopy
from typing import TYPE_CHECKING

from file_reader import FileReader
from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
)
from llm_cache import llm_cache
from openai import RateLimitError
from schemas import (
    ChatHistoryMessage,
    InputDataSchema,
    LLMModels,
    OutputDataSchema,
    StreamingCallbackSchema,
    available_response_structure_types,
)
from utils import (
    context_chat_history_from_dict_to_lc,
    context_chat_history_from_lc_to_dict,
    final_response_formatter,
    get_structured_data_from_llm_response,
    is_openai_o1_model,
    parse_user_input_llm_response_schema,
    safe_format,
)

if TYPE_CHECKING:
    from langchain_core.prompts.chat import MessageLikeRepresentation


def _count_run_llm_exceptions(
    trial_counter: int, max_requests_trials: int, e: Exception
) -> int:
    trial_counter += 1
    if trial_counter >= max_requests_trials:
        print(f"Error invoking LLM: {e}")
        raise Exception(f"Error invoking LLM: {e}") from e
    return trial_counter


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Function for making queries to LLM
    """
    (
        command,
        role_description,
        chat_history,
        model_name,
        temperature,
        should_wait_when_rate_limit_exceeded,
        auth,
        response_structure,
        max_requests_trials,
        streaming_callback_url,
        variables,
    ) = (
        data.command,
        data.role_description,
        data.chat_history,
        data.model_name,
        data.temperature,
        data.should_wait_when_rate_limit_exceeded,
        data.auth,
        data.response_structure,
        data.max_requests_trials,
        data.streaming_callback_url,
        data.variables,
    )
    files_images_messages = []
    variables = variables or {}
    command = safe_format(command, variables)
    chat_history = chat_history or []

    if data.should_add_human_ai_msgs_to_chat_history and data.user_message is not None:
        chat_history.append(
            ChatHistoryMessage(message_type="human", content=data.user_message)
        )

    if response_structure is not None:
        # NOTE: this method works not always, so we should make a hack
        # is_json_schema_valid, _ = validate_json_schema_detailed(response_structure)
        is_json_schema_valid = True
        if list(response_structure.values())[0].startswith(
            tuple(available_response_structure_types)
        ):
            is_json_schema_valid = False
        # use passed values in human-like format
        if is_json_schema_valid is False:
            response_structure = {
                k: safe_format(v, variables) for k, v in response_structure.items()
            }
            response_structure = parse_user_input_llm_response_schema(
                response_structure
            )

    if is_openai_o1_model(model_name):
        temperature = 1

    llm_wrapper = llm_cache.get_model_wrapper(model_name, auth, temperature)
    trial_counter = 1
    result = AIMessage(content="", response_message_type="str")  # str | dict
    chat_history = (
        context_chat_history_from_dict_to_lc([i.model_dump() for i in chat_history])
        if chat_history
        else []
    )
    prompt_list: list[MessageLikeRepresentation] = []
    is_streaming = streaming_callback_url

    if role_description:
        prompt_list.append(
            SystemMessagePromptTemplate.from_template(template=role_description),
        )
    if response_structure is not None:
        prompt_list.append(
            SystemMessage(
                content=(
                    f"You MUST call {llm_wrapper.response_structure_tool(response_structure).name} tool to"
                    "structure your final response to the user."
                ),
            ),
        )
    prompt_list.append(MessagesPlaceholder(variable_name="history"))

    if command:
        files = data.files_base64
        if files is not None:
            # model doesn't support files (only images), so we need to convert it to image
            files_bytes = [
                await FileReader.convert_file_to_image(
                    f"file.{i.extension}",
                    base64.b64decode(i.file_base64),
                )
                for i in files
            ]

            base64_images_all = []
            for images_bytes in files_bytes:
                base64_images_all.extend(
                    [
                        base64.b64encode(image_bytes).decode("utf-8")
                        for image_bytes in images_bytes
                    ]
                )

            message = HumanMessage(
                content=[
                    {"type": "text", "text": command},
                    *[
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}",
                            },
                        }
                        for image_data in base64_images_all
                    ],
                ],
            )
            prompt_list.append(message)
            files_images_messages.append(message)
        else:
            # for anthropic we need to add human message
            if LLMModels.get_key(model_name).startswith(("CLAUDE_",)):
                CommandMessageType = HumanMessage
            else:
                CommandMessageType = SystemMessage
            prompt_list.append(CommandMessageType(content=command))

    # o1 models do not support system messages
    if is_openai_o1_model(model_name):
        prompt_list_copy = deepcopy(prompt_list)
        prompt_list = []
        for msg in prompt_list_copy:
            if isinstance(msg, SystemMessage):
                prompt_list.append(HumanMessage(content=msg.content))
            elif isinstance(msg, SystemMessagePromptTemplate):
                prompt_list.append(HumanMessage(content=msg.prompt.template))  # type: ignore[union-attr]
            else:
                prompt_list.append(msg)

    prompt = ChatPromptTemplate.from_messages(prompt_list)
    messages = prompt.format_messages(history=chat_history)

    while trial_counter <= max_requests_trials:
        try:
            if is_streaming:
                send_streaming_callback = lambda data: (
                    httpx_manager.async_request(
                        method=HTTPMethod.POST,
                        url=streaming_callback_url,
                        data_for_json=data,
                    )
                )

                last_called_tool_name = None
                streaming_result = await llm_wrapper.astream(
                    messages,
                    runnable=None,
                    response_structure=response_structure,
                )
                counter = 0
                async for chunk in streaming_result:
                    streaming_status = "in_progress"
                    if counter == 0:
                        streaming_status = "start"
                    elif chunk.response_metadata.get("finish_reason") in (
                        "stop",
                        "tool_calls",
                    ):
                        streaming_status = "stop"

                    if response_structure:
                        chunk_val = (
                            chunk.tool_call_chunks[0]
                            if chunk.tool_call_chunks
                            else None
                        )
                        if chunk_val:
                            last_called_tool_name = (
                                chunk_val["name"] or last_called_tool_name
                            )
                            llm_response = chunk_val["args"]
                            result.content += llm_response
                        else:
                            llm_response = ""

                        if last_called_tool_name == final_response_formatter.__name__:
                            response = await send_streaming_callback(
                                StreamingCallbackSchema(
                                    response=llm_response,
                                    chunk_number=counter,
                                    streaming_status=streaming_status,
                                ).model_dump()
                            )
                            response.raise_for_status()
                            counter += 1
                    else:
                        result.content += chunk.content
                        response = await send_streaming_callback(
                            StreamingCallbackSchema(
                                response=chunk.content,
                                chunk_number=counter,
                                streaming_status=streaming_status,
                            ).model_dump()
                        )
                        response.raise_for_status()
                        counter += 1

                if response_structure:
                    result.content = json.dumps(json.loads(result.content))
            else:
                llm_result = await llm_wrapper.ainvoke(
                    messages,
                    runnable=None,
                    response_structure=response_structure,
                )
                if response_structure:
                    result.content = json.dumps(
                        get_structured_data_from_llm_response(llm_result, model_name)
                    )
                    result.response_message_type = "dict"
                else:
                    result.content = llm_result.content

            # async for chunk in llm_wrapper.llm_client.astream(
            #     messages
            # ):
            #     # print('chunk', chunk)
            #     print('chunk tool', chunk.tool_call_chunks)
            #     result.content = result.content + chunk.content

            break
        except RateLimitError as e:
            print(f"RateLimitError: {e}")
            if should_wait_when_rate_limit_exceeded:
                # Use regex to find the number of seconds to wait.
                e_content = e.response.json()["error"]["message"]
                match = re.search(r"try again in ([\d.]+)s", e_content)
                wait_time = float(match.group(1)) if match else 10
                await asyncio.sleep(wait_time)

            trial_counter = _count_run_llm_exceptions(
                trial_counter, max_requests_trials, e
            )
        except Exception as e:
            trial_counter = _count_run_llm_exceptions(
                trial_counter, max_requests_trials, e
            )

    if result is None:
        raise Exception(
            "Error invoking LLM - result is None. Probably invalid api key or RateLimitError occurred. Watch logs.",
        )

    if files_images_messages:
        chat_history.extend(files_images_messages)

    print(f"result: {result}")
    llm_response = (
        result.content
        if result.response_message_type == "str"
        else json.loads(result.content)
    )
    chat_history = [
        ChatHistoryMessage(**msg)
        for msg in context_chat_history_from_lc_to_dict(chat_history)
    ]
    if data.should_add_human_ai_msgs_to_chat_history:
        chat_history.append(
            ChatHistoryMessage(
                message_type="ai",
                content=result.content,  # NOTE: we pass result.content here, bc only strings are available
            )
        )

    return OutputDataSchema(response=llm_response, chat_history=chat_history)
