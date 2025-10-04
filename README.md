# Multi-Channel API Hub
One backend for Slack + WhatsApp + Zendesk + Freshdesk. Middleware-style, async, extendable.

## Features
- Single API server handling multiple channel webhooks
- Connector abstraction for Slack, Twilio/WhatsApp, Zendesk, Freshdesk
- Pluggable middleware pipeline for handlers (classification, escalation, storage...)
- Async HTTP calls via httpx, ready for production scaling

## Quickstart (Local)
1. Copy `.env.example` to `.env` and fill credentials
2. Create a virtualenv and install:
