"""Configuration management for the AI Outreach Engine."""

import os
from typing import Optional
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application Configuration
    app_name: str = "AI Outreach Engine"
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    secret_key: str = Field(default="dev_secret_key_change_in_production", env="APP_SECRET_KEY")
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///data/leads.db", env="DATABASE_URL")
    
    # OpenAI Configuration
    openai_api_key: str = Field(default="your_openai_api_key_here", env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    
    # Email Service Configuration
    smtp_server: str = Field(default="smtp.gmail.com", env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    from_email: str = Field(default="noreply@millioutreacher.com", env="FROM_EMAIL")
    from_name: str = Field(default="MilliOutreacher", env="FROM_NAME")
    
    # Email Integration APIs
    gmail_client_id: Optional[str] = Field(default=None, env="GMAIL_CLIENT_ID")
    gmail_client_secret: Optional[str] = Field(default=None, env="GMAIL_CLIENT_SECRET")
    outlook_client_id: Optional[str] = Field(default=None, env="OUTLOOK_CLIENT_ID")
    outlook_client_secret: Optional[str] = Field(default=None, env="OUTLOOK_CLIENT_SECRET")
    
    # Lead Enrichment APIs
    apollo_api_key: Optional[str] = Field(default=None, env="APOLLO_API_KEY")
    clearbit_api_key: Optional[str] = Field(default=None, env="CLEARBIT_API_KEY")
    
    # LinkedIn Integration (Phase 2)
    linkedin_client_id: Optional[str] = Field(default=None, env="LINKEDIN_CLIENT_ID")
    linkedin_client_secret: Optional[str] = Field(default=None, env="LINKEDIN_CLIENT_SECRET")
    
    # CRM Integrations (Phase 2)
    hubspot_api_key: Optional[str] = Field(default=None, env="HUBSPOT_API_KEY")
    salesforce_client_id: Optional[str] = Field(default=None, env="SALESFORCE_CLIENT_ID")
    salesforce_client_secret: Optional[str] = Field(default=None, env="SALESFORCE_CLIENT_SECRET")
    
    # Calendar Integration
    calendar_client_id: Optional[str] = Field(default=None, env="CALENDAR_CLIENT_ID")
    calendar_client_secret: Optional[str] = Field(default=None, env="CALENDAR_CLIENT_SECRET")
    
    # Security
    encryption_key: str = Field(default="dev_encryption_key_change_in_production", env="ENCRYPTION_KEY")
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False
    }


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings
