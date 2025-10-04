from typing import Dict
from .base import AbstractConnector
from ..models.schemas import UnifiedMessage, Channel
from ..config import settings
import httpx
from ..logger import logger
import base64

class ZendeskConnector(AbstractConnector):
    @property
    def base(self):
        if not settings.zendesk_subdomain:
            return None
        return f"https://{settings.zendesk_subdomain}.zendesk.com/api/v2"

    async def verify_request(self, headers: Dict[str, str], body: bytes) -> bool:
        # Zendesk webhooks use an HMAC if configured; often it's authenticated by IP
        return True

    def parse_event(self, headers: Dict[str, str], body: bytes) -> UnifiedMessage:
        payload = httpx.utils.json.loads(body.decode("utf-8"))
        # handle ticket comment webhook
        ticket = payload.get("ticket", {})
        comment = payload.get("comment", {})
        text = comment.get("body", "")
        user_id = comment.get("author_id")
        return UnifiedMessage(
            channel=Channel.zendesk,
            channel_message_id=str(comment.get("id")),
            user_id=str(user_id) if user_id else None,
            text=text,
            raw=payload
        )

    async def send_message(self, message: UnifiedMessage, reply_text: str) -> dict:
        # create a comment on a ticket or create a new ticket
        if not (settings.zendesk_email and settings.zendesk_api_token and self.base):
            raise RuntimeError("Zendesk not configured")
        auth = (f"{settings.zendesk_email}/token", settings.zendesk_api_token)
        async with httpx.AsyncClient(auth=auth) as client:
            # if we have ticket id in metadata, post a comment
            tid = message.metadata.get("ticket_id")
            if tid:
                payload = {"ticket": {"comment": {"body": reply_text}}}
                r = await client.put(f"{self.base}/tickets/{tid}.json", json=payload)
                return r.json()
            # otherwise create simple ticket
            payload = {"ticket": {"subject": "Auto-created by Hub", "comment": {"body": reply_text}}}
            r = await client.post(f"{self.base}/tickets.json", json=payload)
            return r.json()
