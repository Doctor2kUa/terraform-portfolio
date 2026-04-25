import json
import os
import traceback
from typing import Optional
from langgraph.graph import StateGraph, START, END

from consts import (
    DECISION_PROMPT,
    VALIDATION_PROMPT,
    ADMIN_RESPONSE_PROMPT,
    PLAN_PROMPT,
    GENERATE_CHANGES_PROMPT,
    BEST_PRACTICES_ANALYSIS_PROMPT,
)
from schemas import (
    Operation,
    LangSmithAuth,
)
from agents.schemas import (
    AgentState,
)
from utils import (
    get_structured_data_from_llm_response,
)
from langchain_core.messages import SystemMessage, AIMessage
from langsmith import Client as LangSmithClient
from typing import Optional

from agents.test_chat_simulation_agent import run_test_simulation
from context import get_llm_wrapper


class TradeAgentOrchestrator:
    def __init__(
        self,
        langsmith_auth: Optional[LangSmithAuth] = None,
    ):
        self.langsmith_auth = langsmith_auth
        self.langsmith_client = None
        self._setup_langsmith()
        self.graph = self._create_graph()

    def _create_graph(self) -> StateGraph:
        """Create the LangGraph state graph as a proper loop"""
        graph = StateGraph(AgentState)

        # Add nodes
        graph.add_node("prepare_plan", self._prepare_plan)
        graph.add_node("decide_next_step", self._decide_next_step)
        graph.add_node("respond_to_admin", self._respond_to_admin)
        graph.add_node("generate_changes_operations", self._generate_changes_sequence)
        graph.add_node("save_best_practices", self._save_best_practices)
        graph.add_node("run_test_simulation", self._run_test_simulation)
        graph.add_node("validate_completion", self._validate_completion)

        # Start with next_action_to_choose node
        graph.add_edge(START, "prepare_plan")
        graph.add_edge("prepare_plan", "decide_next_step")

        # Conditional edges from next_action_to_choose node to different actions
        graph.add_conditional_edges(
            "decide_next_step",
            self._route_to_action,
            {
                "respond_to_admin": "respond_to_admin",
                "generate_changes_operations": "generate_changes_operations",
                "save_practices": "save_best_practices",
                "run_test_simulation": "run_test_simulation",
                "validate": "validate_completion",
                "end": END,
            },
        )

        # All action nodes go to validation
        graph.add_edge("respond_to_admin", "validate_completion")
        graph.add_edge("generate_changes_operations", "validate_completion")
        graph.add_edge("save_best_practices", "validate_completion")
        graph.add_edge("run_test_simulation", "validate_completion")

        # Validation either loops back to next_action_to_choose or ends
        graph.add_conditional_edges(
            "validate_completion",
            self._should_continue_loop,
            {"continue": "decide_next_step", "end": END},
        )

        return graph.compile()

    async def _prepare_plan(self, state: AgentState) -> AgentState:
        """Generate a plan for the agent to follow"""
        case_id = int(state.input_data.ui_input_data.case_id)
        persona_id = int(state.input_data.ui_input_data.persona_id)
        evaluation_prompt_id = int(state.input_data.ui_input_data.evaluation_prompt_id)
        final_evaluation_prompt_id = int(
            state.input_data.ui_input_data.final_evaluation_prompt_id
        )

        case = next((c for c in state.input_data.cases_list if c.id == case_id), None)
        persona = next(
            (p for p in state.input_data.personas_list if p.id == persona_id), None
        )
        evaluation_prompt = next(
            (
                ep
                for ep in state.input_data.evaluation_prompts_list
                if ep.id == evaluation_prompt_id
            ),
            None,
        )
        final_evaluation_prompt = next(
            (
                fep
                for fep in state.input_data.final_evaluation_prompts_list
                if fep.id == final_evaluation_prompt_id
            ),
            None,
        )

        # Create planning prompt
        planning_prompt = PLAN_PROMPT.format(
            case=case.model_dump() if case else "Not found",
            persona=persona.model_dump() if persona else "Not found",
            evaluation_prompt=(
                evaluation_prompt.model_dump() if evaluation_prompt else "Not found"
            ),
            final_evaluation_prompt=(
                final_evaluation_prompt.model_dump()
                if final_evaluation_prompt
                else "Not found"
            ),
        )

        try:
            # Call LLM to create plan
            response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=planning_prompt)],
                name="prepare_plan",
                response_structure={
                    "properties": {
                        "thoughts": {
                            "type": "string",
                            "description": "Your analysis of what needs to be done",
                        },
                        "plan": {
                            "type": "string",
                            "description": "Step-by-step plan to accomplish the user's request",
                        },
                    },
                    "required": ["thoughts", "plan"],
                },
            )

            # Extract structured response
            response_data = get_structured_data_from_llm_response(
                response, state.input_data.model
            )
            print(f"\n[_prepare_plan] LLM structured response: {response_data}")

            # Store plan in state (don't add to chat history)
            state.plan = response_data.get("plan", "No specific plan generated")

        except Exception as e:
            print(f"Error in plan generation: {e} {traceback.format_exc()}")
            # Fallback plan
            state.plan = "Analyze user request and respond appropriately"

        return state

    async def _decide_next_step(self, state: AgentState) -> AgentState:
        """Decide which action to take next based on request and chat history"""
        # Use LLM wrapper
        chat_history = state.chat_history
        decision_prompt = DECISION_PROMPT.format(plan=state.plan)

        try:
            # Call LLM to decide next step
            response = await get_llm_wrapper().ainvoke(
                chat_history + [SystemMessage(content=decision_prompt)],
                name="decide_next_step",
                response_structure={
                    "properties": {
                        "thoughts": {
                            "type": "string",
                            "description": "Your step-by-step thought process.",
                        },
                        "next_action_to_choose": {
                            "type": "string",
                            "description": "The next action to take. ONLY name, without description",
                        },
                    },
                    "required": ["thoughts", "next_action_to_choose"],
                },
            )
            result_dict = get_structured_data_from_llm_response(
                response, state.input_data.model
            )
            print(f"\n[_decide_next_step] LLM structured response: {result_dict}")
            next_action_to_choose = result_dict["next_action_to_choose"]
            response = SystemMessage(f"Next step is: {next_action_to_choose}")
        except Exception as e:
            print(
                f"Error in next_action_to_choose making: {e} {traceback.format_exc()}"
            )
            response = SystemMessage(
                content=f"Not enough information to make a next_action_to_choose. Next step is: respond_to_admin"
            )
            next_action_to_choose = "respond_to_admin"
        state.next_action = next_action_to_choose
        state.chat_history.append(response)

        return state

    def _route_to_action(self, state: AgentState) -> str:
        """Route to the appropriate action based on next_action_to_choose"""
        return getattr(state, "next_action", "respond_to_admin")

    async def _respond_to_admin(self, state: AgentState) -> AgentState:
        """Node: Respond to admin with current understanding"""
        # Use LLM wrapper

        system_prompt = ADMIN_RESPONSE_PROMPT
        try:
            # Call LLM to understand admin request
            response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=system_prompt)],
                name="respond_to_admin",
                response_structure={
                    "properties": {
                        "reasoning": {
                            "type": "string",
                            "description": "Your analysis",
                        },
                        "response": {
                            "type": "string",
                            "description": "Your response to the admin. Address it to him, including the name, ex: dear user...",
                        },
                    },
                    "required": ["understanding", "planned_actions", "response"],
                },
            )

            # Extract structured response and add to chat history
            response_data = get_structured_data_from_llm_response(
                response, state.input_data.model
            )
            print(f"\n[_respond_to_admin] LLM structured response: {response_data}")
            final_response = AIMessage(
                content=response_data.get("response", "Processing your request...")
            )
            state.chat_history.append(final_response)

        except Exception as e:
            # Handle LLM errors
            error_msg = f"Error communicating with LLM: {str(e)}"
            error_response = AIMessage(content=error_msg)
            state.chat_history.append(error_response)

        return state

    async def _generate_changes_sequence(self, state: AgentState) -> AgentState:
        """Node: Generate sequence of changes based on admin request"""
        # Use LLM wrapper

        # Find entities by ID
        case_id = int(state.input_data.ui_input_data.case_id)
        persona_id = int(state.input_data.ui_input_data.persona_id)
        evaluation_prompt_id = int(state.input_data.ui_input_data.evaluation_prompt_id)
        final_evaluation_prompt_id = int(
            state.input_data.ui_input_data.final_evaluation_prompt_id
        )

        case = next((c for c in state.input_data.cases_list if c.id == case_id), None)
        persona = next(
            (p for p in state.input_data.personas_list if p.id == persona_id), None
        )
        evaluation_prompt = next(
            (
                ep
                for ep in state.input_data.evaluation_prompts_list
                if ep.id == evaluation_prompt_id
            ),
            None,
        )
        final_evaluation_prompt = next(
            (
                fep
                for fep in state.input_data.final_evaluation_prompts_list
                if fep.id == final_evaluation_prompt_id
            ),
            None,
        )

        # Create changes prompt
        changes_prompt = GENERATE_CHANGES_PROMPT.format(
            case=case.model_dump() if case else "Not found",
            persona=persona.model_dump() if persona else "Not found",
            evaluation_prompt=(
                evaluation_prompt.model_dump() if evaluation_prompt else "Not found"
            ),
            final_evaluation_prompt=(
                final_evaluation_prompt.model_dump()
                if final_evaluation_prompt
                else "Not found"
            ),
            plan=state.plan,
            best_practices=state.best_practices,
        )

        try:
            # Call LLM to generate changes
            response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=changes_prompt)],
                name="generate_changes_operations",
                response_structure={
                    "properties": {
                        "analysis": {
                            "type": "string",
                            "description": "Your analysis of what changes are needed",
                        },
                        "operations": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "operation": {
                                        "type": "string",
                                        "enum": ["add", "remove", "replace"],
                                        "description": "Operation type",
                                    },
                                    "entity": {
                                        "type": "string",
                                        "enum": [
                                            "case",
                                            "persona",
                                            "evaluation_prompt",
                                            "final_evaluation_prompt",
                                        ],
                                        "description": "Entity type",
                                    },
                                    "entity_id": {
                                        "type": "integer",
                                        "description": "Entity ID",
                                    },
                                    "field": {
                                        "type": "string",
                                        "description": "Field name to modify",
                                    },
                                    "old_value": {
                                        "type": ["string", "integer", "null"],
                                        "description": "Old value (for replace operations)",
                                    },
                                    "new_value": {
                                        "type": ["string", "integer", "null"],
                                        "description": "New value (for add/replace operations)",
                                    },
                                },
                                "required": [
                                    "operation",
                                    "entity",
                                    "entity_id",
                                    "field",
                                ],
                            },
                            "description": "List of operations to perform",
                        },
                    },
                    "required": ["analysis", "operations"],
                },
            )

            # Extract structured response
            response_data = get_structured_data_from_llm_response(
                response, state.input_data.model
            )
            print(
                f"\n[_generate_changes_sequence] LLM structured response: {response_data}"
            )

            # Convert to Operation objects and store in state
            operations_data = response_data.get("operations", [])
            operations = []
            for op_data in operations_data:
                try:
                    operation = Operation(**op_data)
                    operations.append(operation)
                except Exception as e:
                    print(f"Error creating operation: {e}, skipping: {op_data}")
            operations_str = json.dumps([i.model_dump() for i in operations])

            state.operations = operations
            print(
                f"\n[_generate_changes_sequence] Generated {len(operations)} operations"
            )
            state.chat_history.append(
                SystemMessage(
                    content=f"{response_data.get('analysis', '')}\n{operations_str}"
                )
            )

        except Exception as e:
            print(f"Error in changes generation: {e} {traceback.format_exc()}")
            state.operations = []

        return state

    async def _save_best_practices(self, state: AgentState) -> AgentState:
        """Node: Save best practices for prompt composition"""

        # Prepare chat history for analysis
        chat_history_text = "\n".join(
            [f"{msg.type}: {msg.content}" for msg in state.chat_history]
        )

        # Create best practices analysis prompt
        practices_prompt = BEST_PRACTICES_ANALYSIS_PROMPT.format(
            current_practices=state.best_practices, chat_history=chat_history_text
        )

        try:
            # Call LLM to analyze and manage best practices
            response = await get_llm_wrapper().ainvoke(
                [SystemMessage(content=practices_prompt)],
                name="save_best_practices",
                response_structure={
                    "properties": {
                        "reasoning": {
                            "type": "string",
                            "description": "Your analysis of the chat history and reasoning for the decision",
                        },
                        "operation": {
                            "type": "string",
                            "enum": ["add", "replace", "none"],
                            "description": "Operation to perform on best practices",
                        },
                        "best_practice_thought": {
                            "type": "string",
                            "description": "The new best practice insight (required for add/replace operations)",
                        },
                        "replace_target": {
                            "type": "string",
                            "description": "For replace operations: the existing practice to replace (optional)",
                        },
                    },
                    "required": ["reasoning", "operation"],
                },
            )

            # Extract structured response
            response_data = get_structured_data_from_llm_response(
                response, state.input_data.model
            )
            print(f"\n[_save_best_practices] LLM structured response: {response_data}")

            # Execute the chosen operation
            operation = response_data.get("operation", "none")
            best_practice_thought = response_data.get("best_practice_thought", "")

            if operation == "add" and best_practice_thought:
                # Add new best practice
                if state.best_practices:
                    state.best_practices += f"\n\n• {best_practice_thought}"
                else:
                    state.best_practices = f"• {best_practice_thought}"
                print(f"\n[_save_best_practices] Added new best practice")

            elif operation == "replace" and best_practice_thought:
                # Replace existing practice or add if empty
                replace_target = response_data.get("replace_target", "")
                if replace_target and replace_target in state.best_practices:
                    state.best_practices = state.best_practices.replace(
                        replace_target, best_practice_thought
                    )
                    print(f"\n[_save_best_practices] Replaced existing practice")
                else:
                    # If no specific target or target not found, replace all practices
                    state.best_practices = f"• {best_practice_thought}"
                    print(f"\n[_save_best_practices] Replaced all practices")

            # Add summary message to chat history
            summary_message = SystemMessage(
                content=f"Best practices analysis: {response_data.get('reasoning', 'Analysis completed')}"
            )
            state.chat_history.append(summary_message)

        except Exception as e:
            print(f"Error in best practices analysis: {e} {traceback.format_exc()}")
            # Add error message to chat history
            error_message = SystemMessage(
                content=f"Best practices analysis encountered an error: {str(e)}"
            )
            state.chat_history.append(error_message)

        return state

    async def _run_test_simulation(self, state: AgentState) -> AgentState:
        """Node: Run chat simulation test between personas"""
        return await run_test_simulation(state)

    async def _validate_completion(self, state: AgentState) -> AgentState:
        """Node: Validate if all required tasks are completed"""
        # Use LLM wrapper

        # Create validation prompt
        validation_prompt = VALIDATION_PROMPT.format(
            user_input=state.input_data.ui_input_data.user_input, plan=state.plan
        )

        try:
            # Call LLM to validate completion
            response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=validation_prompt)],
                name="validate_completion",
                response_structure={
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["COMPLETE", "CONTINUE"],
                            "description": "Whether all tasks are complete or more work is needed",
                        },
                        "analysis": {
                            "type": "string",
                            "description": "Analysis of what has been accomplished and what remains",
                        },
                        "missing_tasks": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of tasks that still need to be completed (empty if complete)",
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0,
                            "maximum": 1,
                            "description": "Confidence level in the completion assessment (0.0 to 1.0)",
                        },
                    },
                    "required": ["status", "analysis", "missing_tasks", "confidence"],
                },
            )

            # Extract structured response
            response_data = get_structured_data_from_llm_response(
                response, state.input_data.model
            )
            print(f"\n[_validate_completion] LLM structured response: {response_data}")
            is_complete = response_data.get("status") == "COMPLETE"
            state.should_exit = is_complete
            print(f"\n[_validate_completion] Should exit: {state.should_exit}")

            # Add validation response to chat history
            validation_message = SystemMessage(
                content=f"Validation: {response_data.get('analysis', 'Assessment completed')}"
            )
            state.chat_history.append(validation_message)

        except Exception:
            # If validation fails, continue the loop
            state.should_exit = False

        return state

    def _should_continue_loop(self, state: AgentState) -> str:
        """Conditional edge function to decide whether to continue loop or end"""
        if state.should_exit:
            return "end"
        return "continue"

    def _setup_langsmith(self):
        """Setup LangSmith client if credentials are provided"""
        if not self.langsmith_auth or not self.langsmith_auth.api_key:
            print("No LangSmith credentials provided. Skipping LangSmith setup.")
            return

        try:
            # Set environment variables for LangSmith
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = self.langsmith_auth.api_key

            if self.langsmith_auth.project:
                os.environ["LANGCHAIN_PROJECT"] = self.langsmith_auth.project

            if self.langsmith_auth.endpoint:
                os.environ["LANGCHAIN_ENDPOINT"] = self.langsmith_auth.endpoint

            # Initialize client
            self.langsmith_client = LangSmithClient(
                api_key=self.langsmith_auth.api_key,
                api_url=self.langsmith_auth.endpoint,
            )
            print(f"LangSmith tracing enabled. Project: {self.langsmith_auth.project}")

        except Exception as e:
            print(f"Warning: Failed to setup LangSmith: {e}")
            self.langsmith_client = None
