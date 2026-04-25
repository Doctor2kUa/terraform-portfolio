import traceback
import httpx
from langgraph.graph import StateGraph, START, END

from .schemas import (
    ChatSimulationState,
    AgentState,
    TwoStagePersonaAnalysisOutput,
    TwoStagePersonaResponseOutput,
)
from consts import (
    TEST_SIMULATION_INITIALIZATION_PROMPT,
    TEST_SIMULATION_PERSONA_PROMPT,
    TWO_STAGE_PERSONA_ANALYSIS_PROMPT,
    TWO_STAGE_PERSONA_REACTION_PROMPT,
)
from context import get_llm_wrapper
from utils import get_structured_data_from_llm_response
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from utils import (
    context_chat_history_from_lc_to_dict,
)


async def send_backend_notification(
    backend_url: str,
    event_type: str,
    success: bool,
    data: dict = None,
    error: dict = None,
):
    """Send notification to backend"""
    payload = {
        "event": f"/admin/self-adjust/chat",
        "success": success,
        "data": data,
        "error": error,
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(backend_url, json=payload, timeout=30.0)
            print(f"[BACKEND] Notification sent {response.status_code}: {payload}")
            return True
    except Exception as e:
        print(f"[BACKEND ERROR] Failed to send notification: {e}")
        return False


class TestChatSimulationAgent:
    """Agent for simulating chat between two personas with their respective cases"""

    def __init__(self, message_limit: int = 100):
        self.message_limit = message_limit
        self.graph = self._create_graph()

    def _create_graph(self) -> StateGraph:
        """Create the LangGraph for chat simulation"""
        graph = StateGraph(ChatSimulationState)

        graph.add_node("initialize_simulation", self._initialize_simulation)
        graph.add_node("user_turn", self._user_turn)
        graph.add_node("persona_turn", self._persona_turn)
        graph.add_node("check_continuation", self._check_continuation)
        graph.add_node("finalize_chat", self._finalize_chat)

        graph.add_edge(START, "initialize_simulation")

        graph.add_conditional_edges(
            "initialize_simulation",
            self._route_after_init,
            {"user_turn": "user_turn", "persona_turn": "persona_turn"},
        )

        graph.add_conditional_edges(
            "user_turn",
            self._route_after_turn,
            {
                "continue_persona": "persona_turn",
                "check": "check_continuation",
                "end": "finalize_chat",
            },
        )

        graph.add_conditional_edges(
            "persona_turn",
            self._route_after_turn,
            {
                "continue_user": "user_turn",
                "check": "check_continuation",
                "end": "finalize_chat",
            },
        )

        graph.add_conditional_edges(
            "check_continuation",
            self._should_continue_chat,
            {
                "continue_user": "user_turn",
                "continue_persona": "persona_turn",
                "end": "finalize_chat",
            },
        )

        graph.add_edge("finalize_chat", END)

        return graph.compile()

    async def _initialize_simulation(
        self, state: ChatSimulationState
    ) -> ChatSimulationState:
        """Initialize the chat simulation with first message from user persona"""
        print(
            f"[SIMULATION] Initializing chat simulation with message limit: {self.message_limit}"
        )
        init_prompt = TEST_SIMULATION_INITIALIZATION_PROMPT.format(
            persona_name=state.user_persona.name,
            persona_description=state.user_persona.persona_description,
            goal_description=state.user_persona.goal_description,
            case_title=state.user_case.title,
            case_prompt=state.user_case.prompt,
            case_intro_text=state.user_case.intro_text,
        )

        try:
            # Call LLM to generate user persona's opening message
            response = await get_llm_wrapper().ainvoke(
                [SystemMessage(content=init_prompt)],
                name="initialize_user_persona",
                response_structure={
                    "properties": {
                        "reasoning": {
                            "type": "string",
                            "description": "Reasoning behind the opening message choice",
                        },
                        "opening_message": {
                            "type": "string",
                            "description": "The opening message from user persona",
                        },
                    },
                    "required": ["opening_message", "reasoning"],
                },
            )

            response_data = get_structured_data_from_llm_response(response, state.model)
            print(f"[INITIALIZATION] User persona opening: {response_data}")

            # Add initial message from user persona
            initial_message = HumanMessage(content=response_data["opening_message"])
            state.chat_history.append(initial_message)
            state.message_count = 1
            state.current_turn = "persona"  # Next turn should be persona's response

        except Exception as e:
            print(
                f"[ERROR] Failed to generate opening message: {e} {traceback.format_exc()}"
            )
            # Fallback to simple greeting
            initial_message = HumanMessage(
                content="Hello! I'd like to start our conversation."
            )
            state.chat_history.append(initial_message)
            state.message_count = 1
            state.current_turn = "persona"

        return state

    def _route_after_init(self, state: ChatSimulationState) -> str:
        """Route after initialization based on current_turn"""
        if state.current_turn == "user":
            return "user_turn"
        else:
            return "persona_turn"

    async def _user_turn(self, state: ChatSimulationState) -> ChatSimulationState:
        """Generate message from user persona with their case context"""
        user_system_prompt = TEST_SIMULATION_PERSONA_PROMPT.format(
            role="user persona",
            persona_name=state.user_persona.name,
            persona_description=state.user_persona.persona_description,
            goal_description=state.user_persona.goal_description,
            case_title=state.user_case.title,
            case_prompt=state.user_case.prompt,
            case_intro_text=state.user_case.intro_text,
        )

        try:
            # Call LLM to generate user persona's response
            response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=user_system_prompt)],
                name="user_persona_turn",
                response_structure={
                    "properties": {
                        "reasoning": {
                            "type": "string",
                            "description": "Reasoning behind the response and end decision",
                        },
                        "message": {
                            "type": "string",
                            "description": "The message from user persona",
                        },
                        "should_end_conversation": {
                            "type": "boolean",
                            "description": "Whether this persona wants to end the conversation",
                        },
                    },
                    "required": ["message", "should_end_conversation", "reasoning"],
                },
            )

            response_data = get_structured_data_from_llm_response(response, state.model)
            print(f"[USER PERSONA] Response: {response_data}")

            # Add message to chat history
            user_message = HumanMessage(content=response_data["message"])
            state.chat_history.append(user_message)
            state.message_count += 1

            # Check if user persona wants to end conversation
            if response_data.get("should_end_conversation", False):
                print(
                    f"[USER PERSONA] Requesting to end conversation: {response_data.get('reasoning', '')}"
                )
                state.should_end = True

            state.current_turn = "persona"

        except Exception as e:
            print(f"[ERROR] User persona turn failed: {e} {traceback.format_exc()}")
            state.should_end = True

        return state

    async def _persona_turn(self, state: ChatSimulationState) -> ChatSimulationState:
        """Generate message from persona using two-stage logic"""
        try:
            # Stage 1: Analysis and reaction selection
            available_reactions_str = self._format_available_reactions(
                state.persona.reactions
            )

            analysis_prompt = TWO_STAGE_PERSONA_ANALYSIS_PROMPT.format(
                master_prompt=state.input_data.ui_input_data.master_prompt,
                persona_name=state.persona.name,
                persona_description=state.persona.persona_description,
                case_title=state.persona_case.title,
                case_prompt=state.persona_case.prompt,
                case_intro_text=state.persona_case.intro_text,
                available_reactions=available_reactions_str,
            )

            analysis_response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=analysis_prompt)],
                name="persona_analysis_stage",
                response_structure=TwoStagePersonaAnalysisOutput.model_json_schema(),
            )

            analysis_data = TwoStagePersonaAnalysisOutput(
                **get_structured_data_from_llm_response(analysis_response, state.model)
            )
            print(f"[PERSONA STAGE 1] Analysis: {analysis_data}")

            # Stage 2: Response generation
            selected_reaction_name = analysis_data.selected_reaction
            reaction_prompt = self._get_reaction_prompt(
                state.persona.reactions,
                selected_reaction_name,
            )
            emotions_dict_str = self._format_emotions_dict(state.persona.emotions)

            response_prompt = TWO_STAGE_PERSONA_REACTION_PROMPT.format(
                second_stage_prompt="Second stage prompt placeholder - will be replaced with actual prompt",
                persona_name=state.persona.name,
                persona_description=state.persona.persona_description,
                case_title=state.persona_case.title,
                case_prompt=state.persona_case.prompt,
                case_intro_text=state.persona_case.intro_text,
                emotions_dict=emotions_dict_str,
                reaction_prompt=reaction_prompt,
                self_comment=analysis_data.self_comment,
            )

            response_response = await get_llm_wrapper().ainvoke(
                state.chat_history + [SystemMessage(content=response_prompt)],
                name="persona_response_stage",
                response_structure=TwoStagePersonaResponseOutput.model_json_schema(),
            )

            response_data = TwoStagePersonaResponseOutput(
                **get_structured_data_from_llm_response(response_response, state.model)
            )
            print(f"[PERSONA STAGE 2] Response: {response_data}")

            # Add message to chat history
            state.chat_history.append(AIMessage(content=response_data.message))
            # Add indirect context and notes as system messages
            if response_data.indirect_context:
                state.chat_history.append(
                    SystemMessage(content=f"[SCENE] {response_data.indirect_context}")
                )
            if response_data.notes:
                state.chat_history.append(
                    SystemMessage(content=f"[NOTES] {response_data.notes}")
                )
            state.message_count += 1

            # Log the emotion
            print(f"[PERSONA] Current emotion: {response_data.emotion}")

            # Check if persona wants to end conversation
            if response_data.should_end_dialogue:
                print(f"[PERSONA] Requesting to end conversation")
                state.should_end = True

            state.current_turn = "user"

        except Exception as e:
            print(f"[ERROR] Persona turn failed: {e} {traceback.format_exc()}")
            state.should_end = True

        return state

    def _format_chat_history(self, chat_history: list) -> str:
        """Format chat history for prompt"""
        formatted = []
        for msg in chat_history:
            if isinstance(msg, SystemMessage):
                formatted.append(f"[SYSTEM]: {msg.content}")
            elif isinstance(msg, HumanMessage):
                formatted.append(f"[USER]: {msg.content}")
            elif isinstance(msg, AIMessage):
                formatted.append(f"[ASSISTANT]: {msg.content}")
        return "\n".join(formatted)

    def _format_available_reactions(self, reactions: list[dict]) -> str:
        """Format available reactions for prompt (without prompt field)"""
        formatted = []
        for reaction in reactions:
            name = reaction.get("name", "Unknown")
            description = reaction.get("description", "No description")
            formatted.append(f"- {name}: {description}")
        return "\n".join(formatted)

    def _format_emotions_dict(self, emotions: dict) -> str:
        """Format emotions dictionary for prompt"""
        formatted = []
        for emotion_key, emotion_data in emotions.items():
            description = emotion_data.get("description", "No description")
            formatted.append(f"- {emotion_key}: {description}")
        return "\n".join(formatted)

    def _get_reaction_prompt(
        self, reactions: list[dict], selected_reaction: str
    ) -> str:
        """Get reaction prompt for selected reaction"""
        for reaction in reactions:
            if reaction.get("name") == selected_reaction:
                return reaction.get(
                    "prompt",
                    reaction.get("description", f"React with {selected_reaction}"),
                )
        # Fallback if reaction not found
        return f"React with {selected_reaction}"

    def _route_after_turn(self, state: ChatSimulationState) -> str:
        """Route after each turn based on state"""
        # Check if should end due to persona decision
        if state.should_end:
            return "end"

        # Check if message limit reached
        if state.message_count >= self.message_limit:
            return "end"

        # Continue with next turn
        if state.current_turn == "user":
            return "continue_user"
        else:
            return "continue_persona"

    async def _check_continuation(
        self, state: ChatSimulationState
    ) -> ChatSimulationState:
        """Check if conversation should continue"""
        # This is a checkpoint node - mainly for future extensions
        # Currently just passes through to routing logic
        return state

    def _should_continue_chat(self, state: ChatSimulationState) -> str:
        """Determine if chat should continue or end"""
        if state.should_end or state.message_count >= self.message_limit:
            return "end"

        if state.current_turn == "user":
            return "continue_user"
        else:
            return "continue_persona"

    async def _finalize_chat(self, state: ChatSimulationState) -> ChatSimulationState:
        """Finalize the chat simulation"""
        print(f"[SIMULATION] Chat completed with {state.message_count} messages")

        # Add final system message
        final_message = SystemMessage(
            content=f"Chat simulation completed. Total messages: {state.message_count}"
        )
        state.chat_history.append(final_message)

        return state


async def run_test_simulation(state: AgentState) -> AgentState:
    """Integration function to be called from main agent's _run_test method"""
    ui_data = state.input_data.ui_input_data
    user_case_id = int(ui_data.user_case_id)
    user_persona_id = int(ui_data.user_persona_id)
    persona_case_id = int(ui_data.case_id)
    persona_id = int(ui_data.persona_id)

    get_entity = lambda entity_list, entity_id: next(
        (e for e in entity_list if e.id == entity_id), None
    )
    user_case = get_entity(state.input_data.cases_list, user_case_id)
    user_persona = get_entity(state.input_data.personas_list, user_persona_id)
    persona_case = get_entity(state.input_data.cases_list, persona_case_id)
    persona = get_entity(state.input_data.personas_list, persona_id)

    if not all([user_case, user_persona, persona_case, persona]):
        error_msg = "Missing required entities for chat simulation"
        print(f"[ERROR] {error_msg}")
        state.chat_history.append(SystemMessage(content=error_msg))
        return state

    try:
        # Send simulation start notification
        await send_backend_notification(
            backend_url=state.input_data.backend_url,
            event_type="run_test_simulation",
            success=True,
            data={
                "type": "run_test_simulation",
                "data": {"message": "Simulation started"},
            },
        )

        simulation_agent = TestChatSimulationAgent(message_limit=100)
        internal_simulation_state = ChatSimulationState(
            user_case=user_case,
            user_persona=user_persona,
            persona_case=persona_case,
            persona=persona,
            auth=state.input_data.auth,
            model=state.input_data.model,
        )

        final_simulation_state = await simulation_agent.graph.ainvoke(
            internal_simulation_state
        )
        simulation_chat_history = final_simulation_state["chat_history"]

        state.simulation_chat_history = simulation_chat_history

        simulation_summary = f"Chat simulation completed between:\n"
        simulation_summary += f"- User: {user_persona.name} (Case: {user_case.title})\n"
        simulation_summary += (
            f"- Assistant: {persona.name} (Case: {persona_case.title})\n"
        )
        simulation_summary += f"Total messages: {len(simulation_chat_history)}\n\n"
        simulation_summary_short = simulation_summary

        simulation_summary += "CHAT TRANSCRIPT:\n"
        for i, msg in enumerate(simulation_chat_history, 1):
            if isinstance(msg, SystemMessage):
                simulation_summary += f"{i}. [SYSTEM] {msg.content}\n"
            elif isinstance(msg, HumanMessage):
                simulation_summary += f"{i}. [USER] {msg.content}\n"
            elif isinstance(msg, AIMessage):
                simulation_summary += f"{i}. [ASSISTANT] {msg.content}\n"

        state.admin_response = simulation_summary
        state.chat_history.append(SystemMessage(content=simulation_summary_short))

        # Send simulation end notification
        await send_backend_notification(
            backend_url=state.input_data.backend_url,
            event_type="run_test_simulation",
            success=True,
            data={
                "type": "run_test_simulation",
                "data": {
                    "message": "Simulation ended",
                    "chat_history": context_chat_history_from_lc_to_dict(
                        simulation_chat_history
                    ),
                },
            },
        )

        print("[SIMULATION] Test simulation completed successfully")

    except Exception as e:
        error_msg = f"Chat simulation failed: {str(e)}"
        print(f"[ERROR] {error_msg}\n{traceback.format_exc()}")

        # Send error notification to backend
        await send_backend_notification(
            backend_url=state.input_data.backend_url,
            event_type="run_test_simulation",
            success=False,
            error={"code": 500, "message": error_msg},
        )

        state.chat_history.append(SystemMessage(content=error_msg))

    return state
