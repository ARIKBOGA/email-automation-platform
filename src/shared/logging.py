"""Structured logging configuration."""

import logging
import sys

import structlog

from src.shared.config import settings


def configure_logging() -> None:
    """Configure structured logging with structlog."""
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
            if settings.LOG_FORMAT == "json"
            else structlog.dev.ConsoleRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure Python standard logging to use structlog
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "plain": {
                    "()": structlog.stdlib.ProcessorFormatter,
                    "processor": structlog.dev.ConsoleRenderer(),
                },
                "colored": {
                    "()": structlog.stdlib.ProcessorFormatter,
                    "processor": structlog.dev.ConsoleRenderer(),
                },
            },
            "handlers": {
                "default": {
                    "level": settings.get_log_level(),
                    "class": "logging.StreamHandler",
                    "formatter": "colored",
                    "stream": sys.stdout,
                },
                "file": {
                    "level": settings.get_log_level(),
                    "class": "logging.handlers.RotatingFileHandler",
                    "formatter": "plain",
                    "filename": "logs/app.log",
                    "maxBytes": 10485760,  # 10MB
                    "backupCount": 10,
                },
            },
            "loggers": {
                "": {
                    "handlers": ["default", "file"],
                    "level": settings.get_log_level(),
                    "propagate": True,
                },
                "uvicorn": {
                    "handlers": ["default"],
                    "level": logging.INFO,
                },
                "uvicorn.access": {
                    "handlers": ["default"],
                    "level": logging.INFO,
                    "propagate": False,
                },
            },
        }
    )
