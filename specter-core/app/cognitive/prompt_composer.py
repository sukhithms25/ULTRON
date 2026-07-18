from typing import List, Dict, Any
from app.cognitive.schemas import Context, Prompt

class PromptComposer:
    """Combines system prompts, memories, history, tools, and goals into a unified Prompt."""

    def compose(
        self,
        context: Context,
        system_prompt_template: str,
        constraints: List[str]
    ) -> Prompt:
        """Combines all input details to construct the final system and user prompts."""
        # Compile System Prompt
        constraints_block = "\n".join(f"- {c}" for c in constraints)
        system_prompt = (
            f"{system_prompt_template}\n\n"
            f"### CONSTRAINTS\n"
            f"{constraints_block}"
        )

        # Compile User Prompt incorporating context
        goal_str = context.goal.get("description", str(context.goal))
        task_str = context.task.get("description", str(context.task))
        
        # Memory blocks
        working_mem = context.memory.get("working", "")
        long_term_mem = context.memory.get("long_term", "")
        
        # Tools & plugins
        tools_list = context.tools.get("available", [])
        tools_block = ", ".join(tools_list) if isinstance(tools_list, list) else str(tools_list)
        
        # Conversation state
        messages = context.conversation.get("messages", [])
        conversation_block = ""
        if isinstance(messages, list):
            for msg in messages:
                # Check if msg is a dict or a Pydantic message model
                if hasattr(msg, "role"):
                    conversation_block += f"[{msg.role}]: {msg.content}\n"
                elif isinstance(msg, dict):
                    conversation_block += f"[{msg.get('role')}]: {msg.get('content')}\n"

        user_prompt = (
            f"### CURRENT GOAL\n{goal_str}\n\n"
            f"### ACTIVE TASK\n{task_str}\n\n"
            f"### WORKING MEMORY\n{working_mem}\n\n"
            f"### LONG-TERM MEMORY\n{long_term_mem}\n\n"
            f"### CONVERSATION HISTORY\n{conversation_block}\n"
            f"### AVAILABLE TOOLS\n{tools_block}\n"
        )

        return Prompt(system_prompt=system_prompt, user_prompt=user_prompt)
