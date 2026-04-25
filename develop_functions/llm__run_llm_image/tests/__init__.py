import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Generate Image with LLM",
        description="Request creation of an image of a cat using LLM with OpenAI API key.",
        args_data={
            "command": "Generate image of cat",
            "auth": {
                "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
            },
        },
        returns_data={
            # Expect an image file as output.
        },
    )
]
