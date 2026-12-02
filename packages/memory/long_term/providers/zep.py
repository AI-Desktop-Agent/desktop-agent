import asyncio
from collections.abc import Sequence

from zep_cloud import AddMessage, AsyncZep
from zep_cloud.errors.not_found_error import NotFoundError

from packages.memory.long_term.models import (
    ConversationMessage,
    ConversationScope,
    MemoryContext,
)


class ZepMemoryProvider:
    """Zep Cloud v4 adapter for conversation-based long-term memory."""

    def __init__(self, client: AsyncZep) -> None:
        self.client = client
        self._user_uuids: dict[str, str] = {}
        self._thread_uuids: dict[tuple[str, str], str] = {}
        self._scope_lock = asyncio.Lock()

    async def add_messages(
        self,
        scope: ConversationScope,
        messages: Sequence[ConversationMessage],
    ) -> None:
        thread_uuid = await self._get_thread_uuid(scope)
        zep_messages = [
            AddMessage(role=message.role, content=message.content)
            for message in messages
        ]
        await self.client.thread.add_messages(
            thread_uuid,
            messages=zep_messages,
        )

    async def get_context(
        self,
        scope: ConversationScope,
        query: str,
    ) -> MemoryContext:
        thread_uuid = await self._get_thread_uuid(scope)

        # Zep builds this context from the thread's stored messages, not query.
        response = await self.client.thread.get_context(thread_uuid)
        return MemoryContext(text=response.context or "")

    async def _get_thread_uuid(self, scope: ConversationScope) -> str:
        scope_key = (scope.user_id, scope.thread_id)
        cached_thread_uuid = self._thread_uuids.get(scope_key)
        if cached_thread_uuid is not None:
            return cached_thread_uuid

        async with self._scope_lock:
            cached_thread_uuid = self._thread_uuids.get(scope_key)
            if cached_thread_uuid is not None:
                return cached_thread_uuid

            user_uuid = await self._get_user_uuid(scope.user_id)
            thread = await self.client.thread.create(user_uuid=user_uuid)
            if not thread.uuid_:
                raise RuntimeError("Zep created a thread without returning its UUID.")

            self._thread_uuids[scope_key] = thread.uuid_
            return thread.uuid_

    async def _get_user_uuid(self, user_id: str) -> str:
        cached_user_uuid = self._user_uuids.get(user_id)
        if cached_user_uuid is not None:
            return cached_user_uuid

        try:
            user = await self.client.user.lookup(user_id=user_id)
        except NotFoundError:
            user = await self.client.user.create(user_id=user_id)

        if not user.uuid_:
            raise RuntimeError("Zep user lookup did not return a user UUID.")

        self._user_uuids[user_id] = user.uuid_
        return user.uuid_
