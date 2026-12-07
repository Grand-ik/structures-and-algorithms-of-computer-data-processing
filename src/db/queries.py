"""
SQL queries
"""

SCHEMA: str = """
PRAGMA foreign_keys = ON;

CREATE TABLE coins (
    coin_id INTEGER PRIMARY KEY,
    symbol TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    market_cap_rank INTEGER NOT NULL CHECK (market_cap_rank > 0)
);

CREATE TABLE prices (
    price_id INTEGER PRIMARY KEY,
    coin_id INTEGER NOT NULL REFERENCES coins(coin_id),
    date TEXT NOT NULL,
    price_usd REAL CHECK (price_usd > 0),
    volume_usd REAL CHECK (volume_usd >= 0)
);

CREATE UNIQUE INDEX idx_prices_coin_date ON prices (coin_id, date);
"""

INSERT_COIN: str = """
INSERT INTO coins (coin_id, symbol, name, market_cap_rank)
VALUES (?, ?, ?, ?)
"""

INSERT_PRICE: str = """
INSERT INTO prices (price_id, coin_id, date, price_usd, volume_usd)
VALUES (?, ?, ?, ?, ?)
"""

PRICE_HISTORY: str = """
SELECT date, price_usd
FROM prices
WHERE coin_id = ? AND price_usd IS NOT NULL
ORDER BY date
"""

TOP_COINS: str = """
SELECT coin_id, symbol, market_cap_rank
FROM coins
ORDER BY market_cap_rank, coin_id
LIMIT ?
"""

COINS_WITH_ENOUGH_PRICES: str = """
SELECT coin_id, COUNT(price_usd) AS known_prices
FROM prices
GROUP BY coin_id
HAVING COUNT(price_usd) >= ?
"""

MISSING_QUOTES: str = """
SELECT c.symbol, p.date, p.price_usd, p.volume_usd
FROM prices AS p
INNER JOIN coins AS c ON c.coin_id = p.coin_id
WHERE p.price_usd IS NULL OR p.volume_usd IS NULL
ORDER BY c.symbol, p.date
"""

LATEST_DATE_COVERAGE: str = """
SELECT c.symbol, COUNT(p.price_usd) AS known_prices_on_latest_date
FROM coins AS c
LEFT JOIN prices AS p
    ON p.coin_id = c.coin_id
    AND p.date = (SELECT MAX(date) FROM prices)
GROUP BY c.coin_id, c.symbol
ORDER BY c.symbol
"""
