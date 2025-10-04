from pydantic import BaseModel
from typing import Any, Dict, Optional, List
from enum import Enum

class Channel(str, Enum):
    slack = "slack"
    whatsapp = "whatsapp"
    zendesk = "zendesk"
    freshdesk = "freshdesk"

class UnifiedMessage(BaseModel):
    channel: Channel
    channel_message_id: Optional[str]
    user_id: Optional[str]
    user_name: Optional[str]
    text: str
    raw: Optional[Dict[str, Any]] = {}
    metadata: Optional[Dict[str, Any]] = {}
    attachments: Optional[List[Dict[str, Any]]] = []

class HandlerResult(BaseModel):
    handled: bool = False
    response: Optional[Dict[str, Any]] = None
    escalate: bool = False
    new_ticket: Optional[Dict[str, Any]] = None
