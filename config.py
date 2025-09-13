"""
Configuration settings for MilliOutreacher AI Agent
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # API Keys
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your_anthropic_key_here")
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "your_pinecone_key_here")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your_openai_key_here")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/leads.db")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Application Settings
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "10"))
    
    # AI Model Settings
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gpt-4")
    FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "claude-3-sonnet")
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4000"))
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
    
    # Performance Settings
    CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

settings = Settings()
