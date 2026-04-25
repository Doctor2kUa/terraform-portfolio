import asyncio
from typing import Any

from llm_app.schemas import InputDataSchema as RunLlmInputDataSchema
from llm_app.services import llm__run_llm
from pydantic import BaseModel, Field


class InputDataSchema(RunLlmInputDataSchema):
    variables: list[dict[str, Any]] = Field(
        None,
        description=(
            "List of variables to pass to the command OR response schema."
            "Ex: command - 'Your name is {name}'. variables: [{'name': 'John Doe'}, {'name': 'Jane Smith'}]."
            "You can pass as many variables as you want - the command and response_structure will be executed with them"
            "NOTE: by the amount of variables you pass, you will get the amount of responses. If none, one response will be returned"
        ),
    )

    @classmethod
    def model_json_schema(
        cls, by_alias: bool = True, ref_template: str = "#/$defs/{model}"
    ) -> dict[str, Any]:
        schema = super().model_json_schema(by_alias=by_alias, ref_template=ref_template)
        # we don't need this in batch
        fields_to_delete = [
            "user_message",
            "should_add_human_ai_msgs_to_chat_history",
        ]

        for field in fields_to_delete:
            schema["properties"].pop(field, None)
            if "required" in schema and field in schema["required"]:
                schema["required"].remove(field)

        return schema


class OutputDataSchema(BaseModel):
    responses: list[str | dict]


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    USES llm__run_llm function. Run LLM in parallel
    This is NOT OpenAI batch, bc we need immediate results, not within 24h
    This accepts queries and runs run_llm action for each query asynchronously
    It is used for batch processing of multiple commands at once (multiple calls to llm__run_llm)
    """
    variables = data.variables or [{}]  # to get 1 response
    batch_llm_input_data = [
        RunLlmInputDataSchema(
            **{
                **data.model_dump(),
                "variables": v,
            }
        )
        for v in variables
    ]
    coroutines = [llm__run_llm(input_data) for input_data in batch_llm_input_data]
    results: list[Any] = await asyncio.gather(*coroutines)
    return OutputDataSchema(responses=[result.response for result in results])
