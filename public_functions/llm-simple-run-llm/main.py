import asyncio
import json
import re
from copy import deepcopy
from typing import TYPE_CHECKING

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
)
from openai import RateLimitError
from schemas import (
    ChatHistoryMessage,
    AuthSettings,
    InputDataSchema,
    OutputDataSchema,
    available_response_structure_types,
)
from utils import (
    context_chat_history_from_dict_to_lc,
    context_chat_history_from_lc_to_dict,
    get_structured_data_from_llm_response,
    is_openai_o1_model,
    parse_user_input_llm_response_schema,
)
from llm_cache import llm_cache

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
        response_structure,
    ) = (
        data.command,
        data.role_description,
        data.chat_history or [],
        data.model_name,
        data.response_structure,
    )
    auth = AuthSettings(openai_api_key=data.openai_api_key)
    temperature = 1
    max_requests_trials = 3

    if data.user_message:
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
    prompt_list.append(SystemMessage(content=command))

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
            break
        except RateLimitError as e:
            print(f"RateLimitError: {e}")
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

    llm_response = (
        result.content
        if result.response_message_type == "str"
        else json.loads(result.content)
    )
    chat_history = [
        ChatHistoryMessage(**msg)
        for msg in context_chat_history_from_lc_to_dict(chat_history)
    ]
    chat_history.append(
        ChatHistoryMessage(
            message_type="ai",
            content=result.content,  # NOTE: we pass result.content here, bc only strings are available
        )
    )

    return OutputDataSchema(response=llm_response, chat_history=chat_history)
