from packages.memory.checkpoint.in_memory_store import InMemoryCheckpointStore
from packages.memory.checkpoint.saver import CustomCheckpointer
from packages.memory.checkpoint.store import CheckpointStore


def create_checkpointer(
    store: CheckpointStore | None = None,
) -> CustomCheckpointer:
    """Create a checkpointer, defaulting to the in-memory store."""
    if store is None:
        store = InMemoryCheckpointStore()

    return CustomCheckpointer(store)
