from typing import Dict, Any, List, Optional
from app.cognitive.exceptions import TokenBudgetExceededException

class TokenBudgetTracker:
    """Manages context budget allocations, priorities, truncation, and summaries."""

    def __init__(self, max_tokens: int = 4096):
        self.max_tokens = max_tokens
        # Mapping priority tiers to integer weights
        self.priority_tiers = {
            "CRITICAL": 5,      # Goal, Task
            "HIGH": 4,          # Working Memory
            "MEDIUM": 3,        # Conversation
            "LOW": 2,           # Plugins, Tools
            "VERY_LOW": 1       # Historical Memory, Environment
        }
        # Component mappings to priority levels
        self.component_priorities = {
            "goal": "CRITICAL",
            "task": "CRITICAL",
            "working_memory": "HIGH",
            "conversation": "MEDIUM",
            "plugins": "LOW",
            "tools": "LOW",
            "events": "LOW",
            "historical_memory": "VERY_LOW",
            "environment": "VERY_LOW"
        }

    def get_priority(self, component_name: str) -> str:
        """Get the priority level for a specific context component."""
        return self.component_priorities.get(component_name.lower(), "VERY_LOW")

    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for a text block (rough approximation: 1 token = 4 chars)."""
        return (len(text) + 3) // 4

    def allocate_and_prioritize(self, context_dict: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sort and filter context components based on priorities and fit within max_tokens.
        
        If total estimated tokens exceed max_tokens, components with lower priority
        are truncated or dropped first.
        """
        # Convert all components to string and calculate size
        estimates = []
        for key, val in context_dict.items():
            content_str = str(val)
            tokens = self.estimate_tokens(content_str)
            priority_tier = self.get_priority(key)
            priority_weight = self.priority_tiers[priority_tier]
            estimates.append({
                "key": key,
                "value": val,
                "content": content_str,
                "tokens": tokens,
                "tier": priority_tier,
                "weight": priority_weight
            })

        # Sort: highest weight (CRITICAL) first, then by size descending
        estimates.sort(key=lambda x: (-x["weight"], -x["tokens"]))

        allocated_context = {}
        allocated_tokens = 0

        # High priority parts get allocated first
        for item in estimates:
            if item["weight"] == self.priority_tiers["CRITICAL"]:
                # Critical components must always be allocated, even if they exceed budget
                allocated_context[item["key"]] = item["value"]
                allocated_tokens += item["tokens"]
            else:
                if allocated_tokens + item["tokens"] <= self.max_tokens:
                    allocated_context[item["key"]] = item["value"]
                    allocated_tokens += item["tokens"]
                else:
                    # Truncation/compression strategy:
                    # If it's a conversation and medium priority, we can truncate or compress it
                    if item["key"] == "conversation" and item["tokens"] > 10:
                        truncated_conv = self.truncate_conversation(item["value"], self.max_tokens - allocated_tokens)
                        if truncated_conv:
                            allocated_context[item["key"]] = truncated_conv
                            allocated_tokens += self.estimate_tokens(str(truncated_conv))
                    # Otherwise, it gets dropped
                    pass

        # If critical items exceed budget on their own, throw budget exception
        if allocated_tokens > self.max_tokens:
            raise TokenBudgetExceededException(
                f"Critical context components alone exceed budget: {allocated_tokens}/{self.max_tokens} tokens."
            )

        return allocated_context

    def truncate_conversation(self, conversation_dict: Dict[str, Any], token_headroom: int) -> Optional[Dict[str, Any]]:
        """Truncate older messages in a conversation representation to fit headroom."""
        messages = conversation_dict.get("messages", [])
        if not messages:
            return conversation_dict

        truncated_messages = []
        current_tokens = 0
        
        # Keep most recent messages (traverse backward)
        for msg in reversed(messages):
            msg_str = f"{msg.get('role', '')}: {msg.get('content', '')}"
            tokens = self.estimate_tokens(msg_str)
            if current_tokens + tokens <= token_headroom:
                truncated_messages.insert(0, msg)
                current_tokens += tokens
            else:
                break
                
        if not truncated_messages:
            return None
            
        return {
            "messages": truncated_messages,
            "summary": "Older messages truncated due to token budget limits.",
            "metadata": conversation_dict.get("metadata", {})
        }

    def compress_summary(self, conversation_history: str) -> str:
        """Mock utility to summarize text for budget compression."""
        return f"Summary: Compressed {self.estimate_tokens(conversation_history)} tokens into summary."
