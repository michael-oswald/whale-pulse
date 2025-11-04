"""
Configuration management for Whale Pulse
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration"""

    # API Keys
    ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

    # Database
    DATABASE_PATH = os.getenv("DATABASE_PATH", "./whale_pulse.db")

    # Temporal
    TEMPORAL_ADDRESS = os.getenv("TEMPORAL_ADDRESS", "localhost:7233")
    TEMPORAL_NAMESPACE = os.getenv("TEMPORAL_NAMESPACE", "default")
    TEMPORAL_TASK_QUEUE = os.getenv("TEMPORAL_TASK_QUEUE", "whale-monitor")

    # Application Settings
    TRANSACTION_THRESHOLD_USD = int(
        os.getenv("TRANSACTION_THRESHOLD_USD", "100000")
    )
    POLL_INTERVAL_MINUTES = int(os.getenv("POLL_INTERVAL_MINUTES", "5"))

    # API Endpoints
    ETHERSCAN_API_URL = "https://api.etherscan.io/api"

    @classmethod
    def validate(cls):
        """Validate required configuration"""
        errors = []

        if not cls.ETHERSCAN_API_KEY:
            errors.append("ETHERSCAN_API_KEY is required")
        if not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is required")

        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")

        return True


# Validate on import (optional, can comment out for testing)
# Config.validate()
