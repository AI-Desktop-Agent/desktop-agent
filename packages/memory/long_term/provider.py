from collections.abc import Sequence
from typing import Protocol

from packages.memory.long_term.models import (
    ConversationMessage,
    ConversationScope,
    MemoryContext,
)


class ConversationMemoryProvider(Protocol):
    """Provider-neutral operations supported by conversation memory services."""

    async def add_messages(
        self,
        scope: ConversationScope,
        messages: Sequence[ConversationMessage],
    ) -> None: ...

    async def get_context(
        self,
        scope: ConversationScope,
        query: str,
    ) -> MemoryContext: ...
