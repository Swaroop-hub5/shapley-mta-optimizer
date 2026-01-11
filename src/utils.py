import logging
import os
from typing import Any

def setup_logger(name: str = "MTA_Project") -> logging.Logger:
    """Configures a standard logger for the application."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

def ensure_directory(path: str) -> None:
    """Ensures that a directory exists."""
    if not os.path.exists(path):
        os.makedirs(path)

def format_currency(value: float) -> str:
    """Helper to format currency for the UI."""
    return f"${value:,.2f}"