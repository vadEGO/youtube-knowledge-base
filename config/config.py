"""Configuration settings for the YouTube Knowledge Base bot."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Telegram Bot (optional for testing)
    telegram_bot_token: Optional[str] = None
    
    # Telegram Channel (optional - for posting notifications)
    telegram_channel_id: Optional[str] = None  # Channel username (e.g., "@yourchannel") or ID (e.g., "-1001234567890")
    
    # Database
    database_path: str = "./data/knowledge_base.db"
    
    # Knowledge Base
    knowledge_base_root: str = "./knowledge_base"
    
    # Optional: LLM API keys (can be set via LLM selector)
    openai_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    kimi_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Initialize settings
settings = Settings()

# Ensure directories exist
Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
Path(settings.knowledge_base_root).mkdir(parents=True, exist_ok=True)
