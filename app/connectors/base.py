from abc import ABC, abstractmethod
from ..models.schemas import UnifiedMessage
from typing import Any, Dict

class AbstractConnector(ABC):
    @abstractmethod
    async def verify_request(self, headers: Dict[str, str], body: bytes) -> bool:
        """Return True if webhook request is authentic."""
        raise NotImplementedError()

    @abstractmethod
    def parse_event(self, headers: Dict[str, str], body: bytes) -> UnifiedMessage:
        """Parse incoming webhook payload to UnifiedMessage."""
        raise NotImplementedError()

    @abstractmethod
    async def send_message(self, message: UnifiedMessage, reply_text: str) -> Any:
        """Send a reply back to the channel."""
        raise NotImplementedError()
