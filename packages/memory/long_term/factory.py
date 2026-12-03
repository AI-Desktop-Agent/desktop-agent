import os

from zep_cloud import AsyncZep

from packages.memory.long_term.providers.zep import ZepMemoryProvider
from packages.memory.long_term.service import LongTermMemoryService


def create_zep_memory_service(
    api_key: str | None = None,
) -> LongTermMemoryService:
    """Create the long-term memory service using Zep Cloud."""
    resolved_api_key = api_key or os.getenv("ZEP_API_KEY")
    if not resolved_api_key or not resolved_api_key.strip():
        raise RuntimeError(
            "ZEP_API_KEY must be configured to use Zep long-term memory."
        )

    client = AsyncZep(api_key=resolved_api_key.strip())
    provider = ZepMemoryProvider(client)
    return LongTermMemoryService(provider)
