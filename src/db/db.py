"""
схема и загрузка
"""

import csv
import sqlite3
from pathlib import Path

from pydantic import BaseModel, ValidationError

from src.db.models.csv_rows import CoinRecord, CoinRow, PriceRecord, PriceRow
from src.db.queries import INSERT_COIN, INSERT_PRICE, SCHEMA


def read_rows[T: BaseModel](path: Path, model: type[T]) -> list[tuple[int, T]]:
    """Read rows"""
    records: list[tuple[int, T]] = []

    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, skipinitialspace=True)
        missing = model.model_fields.keys() - set(reader.fieldnames or ())

        if missing:
            raise ValueError(
                f"{path.name} — отсутствуют поля {sorted(missing)}"
            )

        for row in reader:
            location = f"{path.name}, строка {reader.line_num}"
            if None in row or None in row.values():
                print(f"{location} — неверное число полей")
                continue

            try:
                record = model.model_validate(row)
            except ValidationError as exc:
                for issue in exc.errors():
                    field = ".".join([str(part) for part in issue["loc"]])
                    print(f"{location}, поле {field} — {issue['msg']}")
                continue

            records.append((reader.line_num, record))

    return records


def read_coins(path: Path) -> list[CoinRecord]:
    """Read coins"""
    records = []
    ids = set()
    symbols = set()

    for line, coin in read_rows(path, CoinRow):
        if coin.coin_id in ids or coin.symbol in symbols:
            print(f"{path.name}, строка {line} — повторный coin_id или тикер")
            continue

        records.append(
            (coin.coin_id, coin.symbol, coin.name, coin.market_cap_rank)
        )
        ids.add(coin.coin_id)
        symbols.add(coin.symbol)

    return records


# TODO
def read_prices(path: Path, known_coin_ids: set[int]) -> list[PriceRecord]:
    """Read prices"""
    records = []
    ids = set()
    coin_dates = set()

    for line, quote in read_rows(path, PriceRow):
        location = f"{path.name}, строка {line}"
        if quote.coin_id not in known_coin_ids:
            print(f"{location} — неизвестный coin_id {quote.coin_id}")
            continue

        day = quote.date.isoformat()
        coin_date = (quote.coin_id, day)
        if quote.price_id in ids or coin_date in coin_dates:
            print(f"{location} — дубликат котировки")
            continue

        records.append(
            (
                quote.price_id,
                quote.coin_id,
                day,
                quote.price_usd,
                quote.volume_usd,
            )
        )
        ids.add(quote.price_id)
        coin_dates.add(coin_date)

    return records


def load_database(coins_path: Path, prices_path: Path) -> sqlite3.Connection:
    """Load database"""
    coins = read_coins(coins_path)
    if not coins:
        raise ValueError(f"{coins_path.name} — нет ни одной пригодной записи")

    prices = read_prices(prices_path, {coin[0] for coin in coins})

    db = sqlite3.connect(":memory:")
    try:
        db.executescript(SCHEMA)
        with db:
            db.executemany(INSERT_COIN, coins)
            db.executemany(INSERT_PRICE, prices)
    except sqlite3.Error:
        db.close()
        raise

    return db
