from ..models.schemas import UnifiedMessage, HandlerResult
from ..logger import logger
from typing import Dict
import asyncio

async def simple_echo_handler(message: UnifiedMessage) -> HandlerResult:
    # This handler responds to short greetings and returns handled=True
    text = (message.text or "").strip().lower()
    if text in ("hi", "hello", "hey"):
        return HandlerResult(handled=True, response={"text": f"Hello! You said: {message.text}"})
    return HandlerResult(handled=False)

async def escalation_handler(message: UnifiedMessage) -> HandlerResult:
    # If message contains frustration keywords, escalate (create ticket)
    anger_words = ["not working", "angry", "frustrat", "cancelled", "refund", "complain"]
    txt = (message.text or "").lower()
    if any(w in txt for w in anger_words):
        logger.info("Escalation triggered for message %s", message.channel_message_id)
        return HandlerResult(handled=False, escalate=True, new_ticket={"subject": "Escalation: user issue", "body": message.text})
    return HandlerResult(handled=False)

async def logging_handler(message: UnifiedMessage) -> HandlerResult:
    # store minimal logs - in production push to DB/observability
    logger.info("Received message from %s: %s", message.channel, message.text[:120])
    return HandlerResult(handled=False)
