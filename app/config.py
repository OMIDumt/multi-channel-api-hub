from pydantic_settings import BaseSettings
from pydantic import Field, AnyUrl

class Settings(BaseSettings):
    app_host: str = Field("0.0.0.0", env="APP_HOST")
    app_port: int = Field(8000, env="APP_PORT")
    log_level: str = Field("INFO", env="LOG_LEVEL")

    # Slack
    slack_signing_secret: str | None = Field(None, env="SLACK_SIGNING_SECRET")
    slack_bot_token: str | None = Field(None, env="SLACK_BOT_TOKEN")

    # Twilio / WhatsApp
    twilio_account_sid: str | None = Field(None, env="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str | None = Field(None, env="TWILIO_AUTH_TOKEN")
    twilio_whatsapp_number: str | None = Field(None, env="TWILIO_WHATSAPP_NUMBER")

    # Zendesk
    zendesk_subdomain: str | None = Field(None, env="ZENDESK_SUBDOMAIN")
    zendesk_email: str | None = Field(None, env="ZENDESK_EMAIL")
    zendesk_api_token: str | None = Field(None, env="ZENDESK_API_TOKEN")

    # Freshdesk
    freshdesk_domain: str | None = Field(None, env="FRESHDESK_DOMAIN")
    freshdesk_api_key: str | None = Field(None, env="FRESHDESK_API_KEY")

    database_url: str = Field("sqlite+aiosqlite:///./data.db", env="DATABASE_URL")

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
