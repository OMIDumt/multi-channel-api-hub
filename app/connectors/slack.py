import hmac, hashlib, time, json
from typing import Dict
from .base import AbstractConnector
from ..models.schemas import UnifiedMessage, Channel
from ..config import settings
import httpx
from ..logger import logger

class SlackConnector(AbstractConnector):
    signing_secret = settings.slack_signing_secret
    bot_token = settings.slack_bot_token
    api_base = "https://slack.com/api"

    async def verify_request(self, headers: Dict[str, str], body: bytes) -> bool:
        # Simple Slack signing verification
        ts = headers.get("X-Slack-Request-Timestamp", "")
        sig = headers.get("X-Slack-Signature", "")
        if not ts or not sig or not self.signing_secret:
            return False
        # avoid replay attacks
        if abs(time.time() - int(ts)) > 60 * 5:
            return False
        basestring = f"v0:{ts}:{body.decode('utf-8')}".encode("utf-8")
        my_sig = "v0=" + hmac.new(self.signing_secret.encode(), basestring, hashlib.sha256).hexdigest()
        valid = hmac.compare_digest(my_sig, sig)
        logger.debug("Slack verify: %s", valid)
        return valid

    def parse_event(self, headers: Dict[str, str], body: bytes) -> UnifiedMessage:
        payload = json.loads(body.decode("utf-8"))
        # Slack event payload can be complex; this handles message events
        event = payload.get("event", {})
        text = event.get("text", "")
        user = event.get("user") or event.get("bot_id")
        msg_id = event.get("client_msg_id") or event.get("ts")
        return UnifiedMessage(
            channel=Channel.slack,
            channel_message_id=msg_id,
            user_id=user,
            user_name=None,
            text=text,
            raw=payload
        )

    async def send_message(self, message: UnifiedMessage, reply_text: str) -> dict:
        if not self.bot_token:
            raise RuntimeError("Slack bot token not configured")
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(
                f"{self.api_base}/chat.postMessage",
                headers={"Authorization": f"Bearer {self.bot_token}"},
                json={
                    "channel": message.metadata.get("channel_id"),
                    "text": reply_text,
                    "thread_ts": message.channel_message_id
                },
            )
            data = resp.json()
            logger.debug("Slack postMessage response %s", data)
            return data
