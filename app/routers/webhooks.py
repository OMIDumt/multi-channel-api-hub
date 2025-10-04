from fastapi import APIRouter, Request, Header, Response, status
from ..logger import logger
from ..core.middleware import MiddlewarePipeline
from ..core.router import get_connector_for_channel
from ..models.schemas import UnifiedMessage, HandlerResult
from ..services import handlers
from ..config import settings

router = APIRouter()
pipeline = MiddlewarePipeline()
# register handlers (order matters)
pipeline.add(handlers.logging_handler)
pipeline.add(handlers.simple_echo_handler)
pipeline.add(handlers.escalation_handler)

@router.post("/webhook/slack")
async def slack_webhook(request: Request):
    body = await request.body()
    headers = dict(request.headers)
    conn = await get_connector_for_channel("slack")
    verified = await conn.verify_request(headers, body)
    if not verified:
        logger.warning("Slack verification failed")
        return Response("verification failed", status_code=status.HTTP_401_UNAUTHORIZED)
    msg = conn.parse_event(headers, body)
    # enrich metadata with channel id if available in raw
    if "event" in (msg.raw or {}):
        msg.metadata["channel_id"] = msg.raw["event"].get("channel")
    res: HandlerResult = await pipeline.run(msg)
    if res.handled and res.response:
        await conn.send_message(msg, res.response.get("text", ""))
        return {"ok": True}
    if res.escalate and res.new_ticket:
        # create Zendesk ticket as example - in prod, choose target based on routing
        zd = await get_connector_for_channel("zendesk")
        await zd.send_message(msg, res.new_ticket["body"])
        return {"escalated": True}
    return {"ok": True}

@router.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request):
    body = await request.body()
    headers = dict(request.headers)
    conn = await get_connector_for_channel("whatsapp")
    verified = await conn.verify_request(headers, body)
    if not verified:
        logger.warning("Twilio verification failed")
        # Twilio expects 200 to avoid retries sometimes; handle per your strategy
    msg = conn.parse_event(headers, body)
    res = await pipeline.run(msg)
    if res.handled and res.response:
        await conn.send_message(msg, res.response.get("text", ""))
    if res.escalate and res.new_ticket:
        zd = await get_connector_for_channel("zendesk")
        await zd.send_message(msg, res.new_ticket["body"])
    # Twilio expects a 200 with optional XML; we return 200
    return Response(status_code=200)

@router.post("/webhook/zendesk")
async def zendesk_webhook(request: Request):
    body = await request.body()
    headers = dict(request.headers)
    conn = await get_connector_for_channel("zendesk")
    verified = await conn.verify_request(headers, body)
    if not verified:
        logger.warning("Zendesk verification failed")
    msg = conn.parse_event(headers, body)
    res = await pipeline.run(msg)
    # If we want to respond by adding a comment to the ticket:
    if res.handled and res.response:
        await conn.send_message(msg, res.response.get("text", ""))
    return {"ok": True}

@router.post("/webhook/freshdesk")
async def freshdesk_webhook(request: Request):
    body = await request.body()
    headers = dict(request.headers)
    conn = await get_connector_for_channel("freshdesk")
    verified = await conn.verify_request(headers, body)
    if not verified:
        logger.warning("Freshdesk verification failed")
    msg = conn.parse_event(headers, body)
    res = await pipeline.run(msg)
    if res.handled and res.response:
        await conn.send_message(msg, res.response.get("text", ""))
    return {"ok": True}
