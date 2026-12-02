from dataclasses import dataclass
from typing import Literal


MessageRole = Literal["user", "assistant"]


@dataclass(frozen=True)
class ConversationScope:
    """Identifies a user's conversation for a memory provider."""

    user_id: str
    thread_id: str


@dataclass(frozen=True)
class ConversationMessage:
    """A user or assistant message sent to the memory provider."""

    role: MessageRole
    content: str


@dataclass(frozen=True)
class MemoryContext:
    """Provider-generated context relevant to the current conversation."""

    text: str
