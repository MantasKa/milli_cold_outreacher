"""Logging configuration for the AI Outreach Engine."""

import os
import sys
from datetime import datetime
from loguru import logger
from typing import Dict, Any
import json


class LoggingConfig:
    """Centralized logging configuration."""
    
    def __init__(self):
        self.log_dir = "logs"
        self.ensure_log_directory()
        self.setup_logger()
    
    def ensure_log_directory(self) -> None:
        """Ensure logs directory exists."""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
    
    def setup_logger(self) -> None:
        """Configure logger with appropriate handlers."""
        # Remove default handler
        logger.remove()
        
        # Console handler for development
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO",
            colorize=True
        )
        
        # File handler for all logs
        logger.add(
            os.path.join(self.log_dir, "app.log"),
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )
        
        # Error file handler
        logger.add(
            os.path.join(self.log_dir, "errors.log"),
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="ERROR",
            rotation="5 MB",
            retention="90 days",
            compression="zip"
        )
        
        # Performance logs
        logger.add(
            os.path.join(self.log_dir, "performance.log"),
            format="{time:YYYY-MM-DD HH:mm:ss} | {message}",
            level="INFO",
            filter=lambda record: "PERFORMANCE" in record["message"],
            rotation="10 MB",
            retention="30 days"
        )
        
        # API usage logs
        logger.add(
            os.path.join(self.log_dir, "api_usage.log"),
            format="{time:YYYY-MM-DD HH:mm:ss} | {message}",
            level="INFO",
            filter=lambda record: "API_USAGE" in record["message"],
            rotation="10 MB",
            retention="30 days"
        )
    
    @staticmethod
    def log_performance(operation: str, duration: float, **kwargs) -> None:
        """Log performance metrics."""
        log_data = {
            "operation": operation,
            "duration_seconds": duration,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        logger.info(f"PERFORMANCE: {json.dumps(log_data)}")
    
    @staticmethod
    def log_api_usage(service: str, endpoint: str, cost: float = None, **kwargs) -> None:
        """Log API usage for cost tracking."""
        log_data = {
            "service": service,
            "endpoint": endpoint,
            "cost": cost,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        logger.info(f"API_USAGE: {json.dumps(log_data)}")
    
    @staticmethod
    def log_business_event(event_type: str, user_id: int = None, **kwargs) -> None:
        """Log important business events."""
        log_data = {
            "event_type": event_type,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        logger.info(f"BUSINESS_EVENT: {json.dumps(log_data)}")
    
    @staticmethod
    def log_security_event(event_type: str, severity: str = "INFO", **kwargs) -> None:
        """Log security-related events."""
        log_data = {
            "event_type": event_type,
            "severity": severity,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        logger.warning(f"SECURITY_EVENT: {json.dumps(log_data)}")


# Initialize logging configuration
logging_config = LoggingConfig()


def get_logger(name: str = None):
    """Get logger instance."""
    if name:
        return logger.bind(name=name)
    return logger


# Convenience functions
def log_info(message: str, **kwargs) -> None:
    """Log info message."""
    logger.info(message, **kwargs)


def log_warning(message: str, **kwargs) -> None:
    """Log warning message."""
    logger.warning(message, **kwargs)


def log_error(message: str, **kwargs) -> None:
    """Log error message."""
    logger.error(message, **kwargs)


def log_debug(message: str, **kwargs) -> None:
    """Log debug message."""
    logger.debug(message, **kwargs)
