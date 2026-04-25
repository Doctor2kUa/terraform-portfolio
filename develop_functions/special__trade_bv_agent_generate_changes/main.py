import json
import os
import traceback

os.environ["OPENTELEMETRY_CONTEXT"] = "contextvars"

from agents.main_agent import TradeAgentOrchestrator
from schemas import (
    InputDataSchema,
    OutputDataSchema,
    ChatHistoryMessage,
)
from context import set_llm_wrapper
from llm_cache import llm_cache
from utils import (
    context_chat_history_from_dict_to_lc,
    context_chat_history_from_lc_to_dict,
)
from langchain_core.messages import HumanMessage
from agents.schemas import AgentState


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Generate changes using agent for Trade BV Project"""

    original_history = (
        data.ui_input_data.chat_history if data.ui_input_data.chat_history else []
    )
    chat_history = context_chat_history_from_dict_to_lc(
        [msg.model_dump() for msg in original_history]
    )
    chat_history.append(HumanMessage(content=data.ui_input_data.user_input))

    # Set up LLM wrapper in context
    llm_wrapper = llm_cache.get_model_wrapper(data.model, data.auth, temperature=0)
    set_llm_wrapper(llm_wrapper)

    # Initialize agent state
    initial_state = AgentState(input_data=data, chat_history=chat_history)
    orchestrator = TradeAgentOrchestrator(langsmith_auth=data.langsmith_auth)

    try:
        # Configure run metadata for LangSmith
        run_config = {}
        if orchestrator.langsmith_client and data.langsmith_auth:
            run_config = {
                "metadata": {
                    "user_id": data.langsmith_auth.user_id or "unknown",
                    "session_name": data.langsmith_auth.session_name
                    or f"session-{data.ui_input_data.user_case_id}",
                    "case_id": data.ui_input_data.case_id,
                    "persona_id": data.ui_input_data.persona_id,
                    **data.langsmith_auth.metadata,
                },
                "tags": [
                    f"model:{data.model}",
                    f"case:{data.ui_input_data.case_id}",
                    f"persona:{data.ui_input_data.persona_id}",
                ],
            }

        final_state = await orchestrator.graph.ainvoke(initial_state, config=run_config)

        # Convert langchain messages back to ChatHistoryMessage format
        chat_history_output = [
            ChatHistoryMessage(**msg_dict)
            for msg_dict in context_chat_history_from_lc_to_dict(
                final_state["chat_history"]
            )
        ]

        return OutputDataSchema(
            response_to_ui=(
                chat_history_output[-1].content
                if chat_history_output
                else "No response generated"
            ),
            chat_history=chat_history_output,
            operations=final_state["operations"],
            best_practices=final_state["best_practices"],
        )

    except Exception as e:
        # Return error response with original chat history from data
        error_msg = f"Agent execution failed: {str(e)} {traceback.format_exc()}"
        error_history = original_history + [
            ChatHistoryMessage(message_type="ai", content=error_msg)
        ]

        return OutputDataSchema(
            response_to_ui=error_msg, chat_history=error_history, operations=[]
        )


if __name__ == "__main__":
    import asyncio

    with open("test_data2.json", "r") as f:
        test_data = json.load(f)
        sample_data = InputDataSchema(**test_data)
        sample_data.auth.openai_api_key = os.getenv("OPENAI_API_KEY")

        # Configure LangSmith from environment variables
        if os.getenv("LANGCHAIN_API_KEY"):
            sample_data.langsmith_auth.api_key = os.getenv("LANGCHAIN_API_KEY")
            sample_data.langsmith_auth.project = os.getenv(
                "LANGCHAIN_PROJECT", "trade-bv-agent"
            )
            sample_data.langsmith_auth.user_id = "test-user"
            sample_data.langsmith_auth.session_name = "test-session"
            sample_data.langsmith_auth.metadata = {
                "environment": "development",
                "test_run": "true",
            }

    # sample_data.ui_input_data.user_input = "Please improve Miguel's dialogue - he should be more friendly and professional when talking with coffee suppliers"
    sample_data.ui_input_data.user_input = "Run test simuation"

    result = asyncio.run(main_func(sample_data))
