import json
import re
from datetime import datetime
from langchain_core.messages import AIMessage
from schemas import LLMModels


def get_structured_data_from_llm_response(
    result: AIMessage,
    model_name: str,
) -> str | dict:
    """Extract structured data from LLM response based on model type"""
    tool_call_output_str = result.content
    tool_call_output_dict = {}
    tool_name = "final_response_formatter"  # Default tool name
    model_name_enum_key = LLMModels.get_key(model_name)

    if model_name_enum_key.startswith(("DEFAULT", "GPT_", "GROK_", "DEEPSEEK_")):
        tool_call_output = next(
            (
                i
                for i in result.additional_kwargs.get("tool_calls", [])
                if i["function"]["name"] == tool_name
            ),
            None,
        )
        if tool_call_output:
            tool_call_output_dict = json.loads(
                tool_call_output["function"]["arguments"]
            )
    elif model_name_enum_key.startswith("CLAUDE_"):
        tool_call_output = next(
            (i for i in result.tool_calls if i["name"] == tool_name), None
        )
        if tool_call_output:
            tool_call_output_dict = tool_call_output["args"]
    elif model_name_enum_key.startswith("GEMINI_"):
        tool_call_output = result.additional_kwargs.get("function_call", {})
        if tool_call_output:
            tool_call_output_dict = json.loads(tool_call_output["arguments"])
    else:
        raise ValueError(f"Unknown model name: {model_name}")

    return tool_call_output_dict if tool_call_output_dict else tool_call_output_str


def calculate_chat_statistics(chat_history: list) -> dict:
    """Calculate statistics from chat history"""
    if not chat_history:
        return {
            "messages_num": 0,
            "min_response_time": 0.0,
            "voice_messages_using_percentage": 0.0,
            "non_verbal_actions_count": 0,
        }

    messages_num = len(chat_history)
    voice_messages_count = sum(1 for msg in chat_history if msg.audio_file_url)
    voice_messages_using_percentage = (
        (voice_messages_count / messages_num) * 100 if messages_num > 0 else 0.0
    )

    # Calculate response times (simplified - using time between messages)
    response_times = []
    for i in range(1, len(chat_history)):
        try:
            prev_time = datetime.fromisoformat(chat_history[i - 1].created_at)
            curr_time = datetime.fromisoformat(chat_history[i].created_at)
            response_time = (curr_time - prev_time).total_seconds()
            if response_time > 0:
                response_times.append(response_time)
        except Exception:
            continue

    min_response_time = min(response_times) if response_times else 0.0

    # Count non-verbal actions (simplified - counting messages with specific patterns)
    non_verbal_patterns = [
        r"\*[^*]+\*",
        r"\([^)]*action[^)]*\)",
        r"\[[^\]]*gesture[^\]]*\]",
    ]
    non_verbal_actions_count = 0
    for msg in chat_history:
        for pattern in non_verbal_patterns:
            if re.search(pattern, msg.message_text, re.IGNORECASE):
                non_verbal_actions_count += 1
                break

    return {
        "messages_num": messages_num,
        "min_response_time": min_response_time,
        "voice_messages_using_percentage": voice_messages_using_percentage,
        "non_verbal_actions_count": non_verbal_actions_count,
    }
