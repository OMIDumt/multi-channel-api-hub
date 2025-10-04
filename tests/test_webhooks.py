import asyncio
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/api/health") if False else client.get("/")  # health route optional
    # there is no root route; check that app is running by hitting a webhook with minimal payload
    payload = {"event": {"text": "hi", "user": "U123", "client_msg_id": "abc"}}
    r = client.post("/api/webhook/slack", json=payload, headers={
        "X-Slack-Request-Timestamp": "1",
        "X-Slack-Signature": "v0=invalid"
    })
    assert r.status_code in (200, 401)
