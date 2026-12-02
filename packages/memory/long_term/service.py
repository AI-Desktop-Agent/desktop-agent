from packages.memory.long_term.models import (
    ConversationMessage,
    ConversationScope,
    MemoryContext,
)
from packages.memory.long_term.provider import ConversationMemoryProvider


class LongTermMemoryService:
    """Application-facing wrapper around a conversation memory provider."""

    def __init__(self, provider: ConversationMemoryProvider) -> None:
        self.provider = provider

    async def add_turn(
        self,
        scope: ConversationScope,
        user_message: str,
        assistant_message: str,
    ) -> None:
        messages = (
            ConversationMessage(role="user", content=user_message),
            ConversationMessage(role="assistant", content=assistant_message),
        )
        await self.provider.add_messages(scope, messages)

    async def get_context(
        self,
        scope: ConversationScope,
        query: str,
    ) -> MemoryContext:
        return await self.provider.get_context(scope, query)
