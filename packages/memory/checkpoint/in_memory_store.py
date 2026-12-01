from langgraph.checkpoint.memory import InMemorySaver


class InMemoryCheckpointStore(InMemorySaver):
    """Checkpoint store for development that keeps data in process memory."""
