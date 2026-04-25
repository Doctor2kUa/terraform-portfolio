DECISION_PROMPT = """
You are an AI agent that helps modify cases, personas and other data.

Current Plan:
{plan}

Based on the user input, chat history, and the above plan, decide what action to take next:

- "respond_to_admin" - Respond to admin with understanding/clarification
- "generate_changes_operations" - Generate changes to entities prompts
- "save_practices" - Save best practices from successful changes
- "validate" - Check if all tasks are completed
- "run_test_simulation" - Run chat simulation between 2 personas to validate the prompts (can be run only if admin requests it)
- "end" - Exit if everything is done

Consider:
1. What the user is asking for
2. What has already been done (chat history)
3. The current plan and what step should be next
4. Whether changes need to be generated
5. Whether the task appears complete
"""

VALIDATION_PROMPT = """
# Role Description
You are validating whether all requested tasks have been completed.

# User Request: 
{user_input}

# Initial Plan
{plan}

# Task
Review the initial plan. Were ALL requested actions been completed successfully?
If the final message to administrator was not generated, you should continue. You must make sure that final message is generated
If the error was occured, you must generate the message to admin and the flow
"""

PLAN_PROMPT = """
You are an AI agent that helps modify cases, personas and other data.

Review the chat history and current request to create a comprehensive plan of actions.

Current Context:
- Case: {case}
- Persona: {persona}
- Evaluation Prompt: {evaluation_prompt}
- Final Evaluation Prompt: {final_evaluation_prompt}

Based on the chat history and user input, analyze what needs to be done and create a structured plan.

Consider:
1. What the user is asking for
2. What has already been discussed or attempted
3. What specific actions are needed to fulfill the request
4. The logical sequence of these actions

Every plan should end with going to respond_to_admin, because we need to send a final message to the admin
"""

GENERATE_CHANGES_PROMPT = """
You are an AI agent that generates specific changes to cases, personas, and evaluation prompts.

Current Plan:
{plan}

Best Practices to Follow:
{best_practices}

Current Context:
- Case: {case}
- Persona: {persona}
- Evaluation Prompt: {evaluation_prompt}
- Final Evaluation Prompt: {final_evaluation_prompt}

Based on the chat history, user request, plan, and best practices, generate specific operations to modify the data.

Available entities: case, persona, evaluation_prompt, final_evaluation_prompt
Available operations: add, remove, replace
- Add - adds a new value to field in the end
- Remove - removes a substring from field
- Replace - replaces a substring in field with new value. Old value should be a substring that should be replaced

Available fields to change depend on entity type (types are str | int | None):
- case: title, prompt, intro_text, evaluation_prompt_id, final_evaluation_prompt_id
- persona: name, voice, persona_description, goal_description, emotions, reactions, actions
- evaluation_prompt: name, main_prompt, aspects_categories_prompts  
- final_evaluation_prompt: prompt

Generate concrete, actionable changes that will fulfill the user's request.
"""

ADMIN_RESPONSE_PROMPT = """
Your goal is to review all done changes in chat history and make a summary of it to the administrator 
if no changes were performed, say so. add the reason to it
"""

TEST_SIMULATION_INITIALIZATION_PROMPT = """
You are starting a conversation as a user persona. Here are your details:

PERSONA INFORMATION:
- Name: {persona_name}
- Description: {persona_description}
- Goal: {goal_description}

CASE CONTEXT:
- Title: {case_title}
- Description: {case_prompt}
- Intro Text: {case_intro_text}

INSTRUCTIONS:
1. Generate an opening message that starts the conversation naturally
2. Stay true to your persona's personality and goals
3. Consider the case context when crafting your opening
4. Make it engaging and relevant to begin meaningful dialogue
5. Keep it conversational and authentic to your character

Generate your opening message to start this conversation.
"""

TEST_SIMULATION_PERSONA_PROMPT = """
You are acting as a {role} in a chat simulation. Here are your details:

PERSONA INFORMATION:
- Name: {persona_name}
- Description: {persona_description}
- Goal: {goal_description}

CASE CONTEXT:
- Title: {case_title}
- Description: {case_prompt}
- Intro Text: {case_intro_text}

INSTRUCTIONS:
1. Respond as this persona would, staying true to their personality, goals, and the case context
2. Keep responses natural and conversational
3. Consider whether the conversation has reached a natural conclusion based on:
   - Your persona's goals being met or clearly unattainable
   - The case scenario being resolved or clearly going nowhere
   - The conversation becoming repetitive or unproductive
4. If you believe the conversation should end, set should_end_conversation to true and explain why
5. Otherwise, continue the conversation meaningfully

Generate your response as this persona, considering their personality, goals, and the current conversation context.
"""

# Two-stage persona logic prompts

TWO_STAGE_PERSONA_ANALYSIS_PROMPT = """
{master_prompt}

PERSONA INFORMATION:
- Name: {persona_name}
- Description: {persona_description}

CASE CONTEXT:
- Title: {case_title}
- Description: {case_prompt}
- Intro Text: {case_intro_text}

AVAILABLE REACTIONS:
{available_reactions}

INSTRUCTIONS:
1. Analyze the current dialogue context
2. Write a self-comment that will be passed to the reaction prompt
3. Provide context explanation of the dialogue (e.g., "You are currently angry, but remember we almost closed the deal, they made you an offer and now started being rude")
4. Select the most appropriate reaction from the available reactions based on the situation

Consider your persona's personality, the case context, and the flow of conversation to make the best choice.
"""

TWO_STAGE_PERSONA_REACTION_PROMPT = """
{second_stage_prompt}

PERSONA INFORMATION:
- Name: {persona_name}
- Description: {persona_description}

CASE CONTEXT:
- Title: {case_title}
- Description: {case_prompt}
- Intro Text: {case_intro_text}

EMOTIONS DICTIONARY:
{emotions_dict}

REACTION PROMPT:
{reaction_prompt}

INTERNAL COMMENT FROM ANALYSIS STAGE:
{self_comment}

INSTRUCTIONS:
1. Generate a response message that reflects your current emotional state
2. Write indirect context (scene narration that happens outside the client dialogue)
3. Add internal notes (your private thoughts during this dialogue exchange)
4. Choose appropriate emotion from the emotions dictionary
5. Decide if the dialogue should end based on the conversation flow

Stay true to your persona and emotional state while providing meaningful interaction.
"""

BEST_PRACTICES_ANALYSIS_PROMPT = """
You are analyzing chat history to identify and manage best practices for prompt composition and agent behavior.

CURRENT BEST PRACTICES:
{current_practices}

CHAT HISTORY TO ANALYZE:
{chat_history}

INSTRUCTIONS:
1. Review the chat history for successful patterns, effective approaches, or lessons learned
2. Based on the analysis, determine if you need to add a new best practice or replace an existing one
3. Focus on actionable insights that can improve future agent performance
4. Consider patterns in user requests, successful responses, error handling, or workflow optimization

DECISION CRITERIA:
- ADD: When you identify a new valuable practice not covered in current practices
- REPLACE: When you find a better approach that supersedes an existing practice
- If no significant insights are found, you may choose to not make changes

Generate your analysis and decision about best practices management.
"""
