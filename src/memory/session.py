from uuid import uuid4


class Session:
    """Holds a stable thread_id for the duration of one CLI session."""

    def __init__(self) -> None:
        self.thread_id: str = str(uuid4())

    def get_config(self) -> dict:
        """Return the LangGraph runnable config keyed by thread_id."""
        return {"configurable": {"thread_id": self.thread_id}}
