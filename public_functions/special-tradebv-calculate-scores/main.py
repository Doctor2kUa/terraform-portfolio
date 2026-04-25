from typing import Literal, TypeAlias
from langchain_core.messages import SystemMessage

from schemas import (
    InputDataSchema,
    OutputAnalysisSchema,
    OutputDataSchema,
    StatisticsSchema,
    FeedbackSchema,
)
from context import get_llm_wrapper
from utils import get_structured_data_from_llm_response, calculate_chat_statistics

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Calculate final analysis scores based on chat history and analysis"""
    chat_history = data.chat_history
    final_analysis = data.final_analysis
    sections_analysis = data.sections_analysis
    model_name = "gpt-4.1"

    # Prepare chat history text for prompt
    chat_history_text = "\n".join(
        [f"{msg.message_type.upper()}: {msg.message_text}" for msg in chat_history]
    )

    # Create evaluation prompt
    evaluation_prompt = f"""
    You are an expert evaluator analyzing a conversation and providing comprehensive scoring.

    Based on this information, evaluate the conversation and provide detailed scoring. Focus on:
    - Communication skills and clarity
    - Creativity in responses and problem-solving
    - Leadership qualities demonstrated
    - Overall conversation quality

    Provide specific scores (0-100) for each category, calculate a total score, and give constructive feedback.

    CONVERSATION HISTORY:
    {chat_history_text}

    FINAL ANALYSIS:
    {final_analysis}

    SECTIONS ANALYSIS:
    {sections_analysis}
    """

    chat_data = data.chat_data
    try:
        # Call LLM with GPT-4.1
        response = await get_llm_wrapper().ainvoke(
            [SystemMessage(content=evaluation_prompt)],
            name="calculate_final_analysis_scores",
            model=model_name,
            response_structure={
                "type": "object",
                "properties": {
                    "reasoning": {
                        "type": "string",
                        "description": "Your thoughts before writing the response",
                    },
                    "duration_seconds": {
                        "type": "integer",
                        "description": "Duration in seconds",
                    },
                    "scores": {
                        "type": "object",
                        "properties": {
                            "Communication": {
                                "type": "integer",
                                "minimum": 0,
                                "maximum": 100,
                            },
                            "Creativity": {
                                "type": "integer",
                                "minimum": 0,
                                "maximum": 100,
                            },
                            "Leadership": {
                                "type": "integer",
                                "minimum": 0,
                                "maximum": 100,
                            },
                        },
                        "required": ["Communication", "Creativity", "Leadership"],
                    },
                    "total_score": {"type": "integer", "minimum": 0, "maximum": 100},
                    "total_score_description": {
                        "type": "string",
                        "description": "Description of the total score",
                    },
                    "feedback": {
                        "type": "object",
                        "properties": {
                            "strong_points": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of strong points",
                            },
                            "weak_points": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of areas for improvement",
                            },
                        },
                        "required": ["strong_points", "weak_points"],
                    },
                },
                "required": [
                    "reasoning",
                    "duration_seconds",
                    "scores",
                    "total_score",
                    "total_score_description",
                    "feedback",
                ],
            },
        )

        # Extract structured response
        llm_response_data = get_structured_data_from_llm_response(response, model_name)

        # Calculate core function statistics
        statistics = calculate_chat_statistics(chat_history)

        # Create response schemas
        feedback = FeedbackSchema(
            strong_points=llm_response_data["feedback"]["strong_points"],
            weak_points=llm_response_data["feedback"]["weak_points"],
        )

        statistics_schema = StatisticsSchema(
            messages_num=statistics["messages_num"],
            min_response_time=statistics["min_response_time"],
            voice_messages_using_percentage=statistics[
                "voice_messages_using_percentage"
            ],
            non_verbal_actions_count=statistics["non_verbal_actions_count"],
        )

        # Return final output
        analysis = OutputAnalysisSchema(
            reasoning=llm_response_data["reasoning"],
            duration_seconds=llm_response_data["duration_seconds"],
            scores=llm_response_data["scores"],
            total_score=llm_response_data["total_score"],
            total_score_description=llm_response_data["total_score_description"],
            statistics=statistics_schema,
            feedback=feedback,
        )

        # change chat data
        chat_data.analysis_file_url = data.analysis_file_url
        chat_data.total_score = llm_response_data["total_score"]
        chat_data.duration_seconds = llm_response_data["duration_seconds"]

        return OutputDataSchema(analysis=analysis, chat_data=chat_data)

    except Exception as e:
        # Fallback response in case of error
        print(f"Error in LLM evaluation: {e}")

        # Calculate basic statistics even on error
        statistics = calculate_chat_statistics(chat_history)
        statistics_schema = StatisticsSchema(
            messages_num=statistics["messages_num"],
            min_response_time=statistics["min_response_time"],
            voice_messages_using_percentage=statistics[
                "voice_messages_using_percentage"
            ],
            non_verbal_actions_count=statistics["non_verbal_actions_count"],
        )

        fallback_feedback = FeedbackSchema(
            strong_points=["Analysis could not be completed"],
            weak_points=["Error occurred during evaluation"],
        )

        analysis = OutputAnalysisSchema(
            reasoning="Error occurred during LLM evaluation",
            duration_seconds=0,
            scores={"Communication": 50, "Creativity": 50, "Leadership": 50},
            total_score=50,
            total_score_description="Average (evaluation error)",
            statistics=statistics_schema,
            feedback=fallback_feedback,
        )
        return OutputDataSchema(analysis=analysis, chat_data=chat_data)
