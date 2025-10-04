from ..models.schemas import UnifiedMessage
from ..connectors.slack import SlackConnector
from ..connectors.twilio_whatsapp import TwilioWhatsAppConnector
from ..connectors.zendesk import ZendeskConnector
from ..connectors.freshdesk import FreshdeskConnector
from ..logger import logger
from typing import Dict

CONNECTOR_MAP = {
    "slack": SlackConnector(),
    "whatsapp": TwilioWhatsAppConnector(),
    "zendesk": ZendeskConnector(),
    "freshdesk": FreshdeskConnector()
}

async def get_connector_for_channel(channel_name: str):
    return CONNECTOR_MAP.get(channel_name)
