"""
Configuration Module
Centralized configuration for the warehouse reorder system.
"""

import os
from typing import Optional


class Config:
    """Application configuration."""
    
    # Database
    DB_PATH = os.getenv("DB_PATH", "warehouse.db")
    
    # Email Configuration
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")
    RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", "")
    
    # Scraper Configuration
    SCRAPER_TIMEOUT = int(os.getenv("SCRAPER_TIMEOUT", "10"))
    SCRAPER_DELAY = float(os.getenv("SCRAPER_DELAY", "1.0"))
    MAX_RESULTS_PER_VENDOR = int(os.getenv("MAX_RESULTS_PER_VENDOR", "5"))
    
    # AI Agent Configuration
    PRICE_WEIGHT = float(os.getenv("PRICE_WEIGHT", "0.7"))
    AVAILABILITY_WEIGHT = float(os.getenv("AVAILABILITY_WEIGHT", "0.3"))
    MIN_RELEVANCE_SCORE = float(os.getenv("MIN_RELEVANCE_SCORE", "0.3"))
    
    # Workflow Configuration
    AUTO_RUN_INTERVAL = int(os.getenv("AUTO_RUN_INTERVAL", "3600"))  # seconds
    
    @classmethod
    def load_from_file(cls, config_file: str = "config.env"):
        """Load configuration from a file."""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        os.environ[key] = value
            
            # Reload config values
            cls.DB_PATH = os.getenv("DB_PATH", "warehouse.db")
            cls.SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            cls.SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
            cls.SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
            cls.SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")
            cls.RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", "")

