"""
CSV row models
"""

from datetime import date as datetime_date
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    Field,
    StringConstraints,
    field_validator,
)


def parse_csv_int(value: object) -> object:
    """Parse csv int"""
    if isinstance(value, str):
        return int(value)
    return value


type SqlInt = Annotated[
    int,
    Field(strict=True, gt=0, le=2**63 - 1),
    BeforeValidator(parse_csv_int),
]
type Ticker = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1)
]
type NonEmptyText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]
type PositivePrice = Annotated[float, Field(gt=0, allow_inf_nan=False)]
type NonNegativeVolume = Annotated[float, Field(ge=0, allow_inf_nan=False)]
type CoinRecord = tuple[int, str, str, int]
type PriceRecord = tuple[int, int, str, float | None, float | None]


class CoinRow(BaseModel):
    """Coin row model"""

    coin_id: SqlInt
    symbol: Ticker
    name: NonEmptyText
    market_cap_rank: SqlInt


class PriceRow(BaseModel):
    """Price row model"""

    price_id: SqlInt
    coin_id: SqlInt
    date: datetime_date
    price_usd: PositivePrice | None
    volume_usd: NonNegativeVolume | None

    @field_validator("date", mode="before")
    @classmethod
    def parse_csv_date(cls, value: object) -> object:
        """Parse csv date"""
        if isinstance(value, str):
            return datetime_date.fromisoformat(value.strip())
        return value

    @field_validator("price_usd", "volume_usd", mode="before")
    @classmethod
    def blank_to_none(cls, value: object) -> object:
        """Convert blank string to None"""
        if isinstance(value, str) and not value.strip():
            return None
        return value
