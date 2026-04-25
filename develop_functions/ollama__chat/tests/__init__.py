import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Ollama chat",
        description="Ollama chat",
        args_data={
            "url": os.environ.get(
                "OLLAMA_CONNECTION_STRING", "<OLLAMA_CONNECTION_STRING>"
            ),
            "model": "mistral",
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "get_weather",
                        "description": "Get the weather in a given city",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "city": {
                                    "type": "string",
                                    "description": "The city to get the weather for",
                                }
                            },
                            "required": ["city"],
                        },
                    },
                },
            ],
            "messages": [
                {"role": "user", "content": "what is the weather in tokyo?"},
                {
                    "role": "tool",
                    "content": "11 degrees celsius",
                    "tool_name": "get_weather",
                },
            ],
        },
        returns_data={
            "response": [
                {
                    "model": "mistral",
                    "created_at": "2025-08-08T17:07:50.976662614Z",
                    "message": {
                        "role": "assistant",
                        "content": " It seems that the current temperature in Tokyo is around 11 degrees Celsius. However, for the most accurate and up-to-date information on the weather, it's best to consult a reliable weather service or website.",
                    },
                    "done_reason": "stop",
                    "done": True,
                    "total_duration": 17514890597,
                    "load_duration": 19144076,
                    "prompt_eval_count": 28,
                    "prompt_eval_duration": 4227679947,
                    "eval_count": 49,
                    "eval_duration": 13266668570,
                }
            ],
        },
    )
]
