from typing import Dict, Any, List, Optional
from app.cognitive.schemas import Conversation, Message

class ConversationManager:
    """Manages active conversation structures, message logs, and history summaries."""

    def __init__(self, conversation: Optional[Conversation] = None):
        self.conversation = conversation or Conversation()

    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> Message:
        """Appends a new message to the active conversation history."""
        msg = Message(role=role, content=content, metadata=metadata or {})
        self.conversation.messages.append(msg)
        return msg

    def update_summary(self, summary_text: str) -> None:
        """Sets or updates the summary of historical conversation context."""
        self.conversation.summary = summary_text

    def set_metadata_key(self, key: str, value: Any) -> None:
        """Attaches tracking metadata to the conversation model."""
        self.conversation.metadata[key] = value

    def get_messages(self) -> List[Message]:
        """Retrieves list of messages in chronological order."""
        return self.conversation.messages

    def clear(self) -> None:
        """Resets conversation state."""
        self.conversation = Conversation()
