import json
import re

from jsonschema import SchemaError
from jsonschema.validators import validator_for
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.messages.utils import messages_from_dict
from schemas import LLMModels


async def final_response_formatter(response_dict: dict) -> None:  # noqa
    return None


def context_chat_history_from_dict_to_lc(
    chat_history: list[dict],
) -> list[BaseMessage]:
    """
    Turns list of dicts to list of langchain messages
    chat history structure: {"message_type": "human | system | ai", "content": str}
    """
    return messages_from_dict(
        [
            {"data": {"content": msg["content"]}, "type": msg["message_type"]}
            for msg in chat_history
        ],
    )


def context_chat_history_from_lc_to_dict(
    chat_history: list[BaseMessage],
) -> list[dict]:
    """
    Turns list of langchain messages to list of dicts
    chat history structure: {"message_type": "human | system | ai", "content": str}
    """
    return [
        {
            "message_type": msg.type,
            "content": msg.content,
        }
        for msg in chat_history
    ]


def is_openai_o1_model(model_name: str) -> bool:
    return model_name in [
        LLMModels.GPT_OPENAI_O1,
        LLMModels.GPT_OPENAI_O1_MINI,
    ]


def get_structured_data_from_llm_response(
    result: AIMessage,
    model_name: str,
) -> str | dict:
    tool_call_output_str = result.content
    tool_call_output_dict = {}  # noqa
    tool_name = final_response_formatter.__name__
    model_name_enum_key = LLMModels.get_key(model_name)

    if model_name_enum_key.startswith(
        ("DEFAULT", "GPT_", "GROK_", "DEEPSEEK_", "MISTRAL_")
    ):
        tool_call_output = next(
            (
                i
                for i in result.additional_kwargs.get("tool_calls", [])
                if i["function"]["name"] == tool_name
            ),
            None,
        )
        if tool_call_output and "function" in tool_call_output:
            tool_call_output_dict = json.loads(
                tool_call_output["function"]["arguments"]
            )
    elif model_name_enum_key.startswith("CLAUDE_"):
        tool_call_output = next(
            (i for i in result.tool_calls if i["name"] == tool_name), None
        )
        if tool_call_output and "args" in tool_call_output:
            tool_call_output_dict = tool_call_output["args"]
    elif model_name_enum_key.startswith("GEMINI_"):
        tool_call_output = result.additional_kwargs.get("function_call", {})
        if tool_call_output and "arguments" in tool_call_output:
            tool_call_output_dict = json.loads(tool_call_output["arguments"])
    elif model_name_enum_key.startswith("QWEN_"):
        # Qwen models use OpenAI-compatible tool calling format
        tool_call_output = next(
            (
                i
                for i in result.additional_kwargs.get("tool_calls", [])
                if i["function"]["name"] == tool_name
            ),
            None,
        )
        if tool_call_output and "function" in tool_call_output:
            tool_call_output_dict = json.loads(
                tool_call_output["function"]["arguments"]
            )
    else:
        raise ValueError(f"Unknown model name: {model_name}")
    return tool_call_output_dict if tool_call_output_dict else tool_call_output_str


def validate_json_schema_detailed(data: dict) -> tuple[bool, str]:
    """
    Detailed validation with error reporting
    """
    if not isinstance(data, dict):
        return False, "Input is not a dictionary"

    try:
        # Get the appropriate validator class
        validator_class = validator_for(data)
        validator_class.check_schema(data)
        if not all(i in data for i in ["properties", "type"]):
            raise ValueError(
                "Invalid schema format: 'properties' and 'type' are required"
            )
        return True, "Valid JSON Schema"
    except SchemaError as e:
        return False, f"Invalid JSON Schema: {e.message}"
    except ValueError as e:
        return False, f"Invalid schema format: {str(e)}"
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"


def parse_user_input_llm_response_schema(data: dict) -> dict:
    """
    Parse the LLM response schema from user input and convert it to JSON schema
    example:
        {
            "response": "str. Response"
            "choose_from_list": "str. Choose from list {list_of_strings}",
            "choose_from_list_of_dicts": "dict. Choose from a list of dicts {list_of_dictionaries}"
        }
    """
    if not isinstance(data, dict):
        raise ValueError("Input is not a dictionary")
    schema = {"type": "object", "properties": {}, "required": list(data.keys())}

    for key, type_description in data.items():
        try:
            type_part, description = type_description.split(".", 1)
        except ValueError:
            type_part = type_description
            description = ""

        type_part = type_part.strip().lower()
        match type_part:
            case "str":
                schema_property = {"type": "string"}
            case "int":
                schema_property = {"type": "integer"}
            case "float":
                schema_property = {"type": "number"}
            case "bool":
                schema_property = {"type": "boolean"}
            case "list":
                schema_property = {"type": "array"}
            case "dict":
                schema_property = {"type": "object"}
            case _:
                schema_property = {"type": "string"}

        schema_property["description"] = description
        schema["properties"][key] = schema_property
    return schema


def safe_format(template, variables):
    """Works like str.format, but safe"""

    def replacer(match):
        key = match.group(1)
        return str(
            variables.get(key, match.group(0))
        )  # Keep placeholder if key not found

    return re.sub(r"{(\w+)}", replacer, template)
