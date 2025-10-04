import base64
from typing import Dict
from .base import AbstractConnector
from ..models.schemas import UnifiedMessage, Channel
from ..config import settings
import httpx
from ..logger import logger
from urllib.parse import parse_qs

class TwilioWhatsAppConnector(AbstractConnector):
    account = settings.twilio_account_sid
    token = settings.twilio_auth_token
    api_base = "https://api.twilio.com/2010-04-01"

    async def verify_request(self, headers: Dict[str, str], body: bytes) -> bool:
        # Twilio request validation can be implemented (X-Twilio-Signature)
        # For brevity we skip detailed validation here; in prod, implement per Twilio docs.
        return True

    def parse_event(self, headers: Dict[str, str], body: bytes) -> UnifiedMessage:
        # Twilio sends application/x-www-form-urlencoded payload
        raw = parse_qs(body.decode("utf-8"))
        text = raw.get("Body", [""])[0]
        from_number = raw.get("From", [""])[0]
        message_sid = raw.get("MessageSid", [""])[0]
        return UnifiedMessage(
            channel=Channel.whatsapp,
            channel_message_id=message_sid,
            user_id=from_number,
            text=text,
            raw={k: v[0] for k, v in raw.items()}
        )

    async def send_message(self, message: UnifiedMessage, reply_text: str) -> dict:
        if not (self.account and self.token and settings.twilio_whatsapp_number):
            raise RuntimeError("Twilio config missing")
        url = f"{self.api_base}/Accounts/{self.account}/Messages.json"
        payload = {
            "From": settings.twilio_whatsapp_number,
            "To": message.user_id,
            "Body": reply_text
        }
        async with httpx.AsyncClient(auth=(self.account, self.token)) as client:
            resp = await client.post(url, data=payload, timeout=10)
            logger.debug("Twilio response %s", resp.text)
            return resp.json()
