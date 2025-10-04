from typing import Dict
from .base import AbstractConnector
from ..models.schemas import UnifiedMessage, Channel
from ..config import settings
import httpx
from ..logger import logger
import base64

class FreshdeskConnector(AbstractConnector):
    @property
    def base(self):
        if not settings.freshdesk_domain:
            return None
        return f"https://{settings.freshdesk_domain}.freshdesk.com/api/v2"

    async def verify_request(self, headers: Dict[str, str], body: bytes) -> bool:
        return True

    def parse_event(self, headers: Dict[str, str], body: bytes) -> UnifiedMessage:
        payload = httpx.utils.json.loads(body.decode("utf-8"))
        # sample: incoming ticket/event
        text = payload.get("description") or payload.get("body", "")
        uid = payload.get("requester_id") or payload.get("source")
        return UnifiedMessage(
            channel=Channel.freshdesk,
            channel_message_id=str(payload.get("id", "")),
            user_id=str(uid) if uid else None,
            text=text,
            raw=payload
        )

    async def send_message(self, message: UnifiedMessage, reply_text: str) -> dict:
        if not (settings.freshdesk_api_key and self.base):
            raise RuntimeError("Freshdesk not configured")
        auth = (settings.freshdesk_api_key, "X")
        async with httpx.AsyncClient(auth=auth) as client:
            tid = message.metadata.get("ticket_id")
            if tid:
                r = await client.post(f"{self.base}/tickets/{tid}/notes", json={"body": reply_text})
                return r.json()
            payload = {"subject": "Auto-created by Hub", "description": reply_text, "email": message.user_id or "unknown"}
            r = await client.post(f"{self.base}/tickets", json=payload)
            return r.json()
