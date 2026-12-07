"""
Application settings
"""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # CSV files
    coins_path: Path = Path("data/coins.csv")
    prices_path: Path = Path("data/prices.csv")
    # Reports
    report_dir: Path = Path("report")

    # TOP k
    k: int = 2


def get_settings() -> Settings:
    """Get application settings"""
    return Settings()
