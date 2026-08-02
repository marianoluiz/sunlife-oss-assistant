import logging
import threading
from collections import deque
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class AssistantState:
    # Shared state between the assistant worker thread and the UI thread.
    # All reads/writes go through the lock so the UI can snapshot safely.
    status: str = "listening"
    conversation: deque = field(default_factory=lambda: deque(maxlen=50))
    logs: deque = field(default_factory=lambda: deque(maxlen=100))
    running: bool = True
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def set_status(self, status: str) -> None:
        with self._lock:
            self.status = status

    def add_entry(self, role: str, text: str) -> None:
        # role is "user" or "assistant"; keeps a rolling chat history
        with self._lock:
            self.conversation.append({"role": role, "text": text})

    def add_log(self, line: str) -> None:
        with self._lock:
            self.logs.append(line)

    def get_status(self) -> str:
        with self._lock:
            return self.status

    def get_conversation(self) -> list[dict]:
        with self._lock:
            return list(self.conversation)

    def get_logs(self) -> list[str]:
        with self._lock:
            return list(self.logs)


class StateLogHandler(logging.Handler):
    # Routes log records into the UI panel instead of stdout/stderr
    def __init__(self, state: AssistantState) -> None:
        super().__init__()
        self._state = state

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self._state.add_log(self.format(record))
        except Exception:
            pass
