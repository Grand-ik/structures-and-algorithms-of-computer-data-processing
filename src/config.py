"""
Application settings
"""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # CSV files
    coins_path = Path("data/coins.csv")
    prices_path = Path("data/prices.csv")
    # Reports
    report_dir: Path = Path("report")


def get_settings() -> Settings:
    """Get application settings"""
    return Settings()
