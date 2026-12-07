"""
Алгоритмическая задача
"""

import sqlite3

import pandas as pd

from src.db.queries import PRICE_HISTORY


def best_trade(db: sqlite3.Connection, coin_id: int, k: int) -> float:
    """Best trade"""
    if not isinstance(k, int) or isinstance(k, bool) or k < 0:
        raise ValueError("k должно быть целым неотрицательным числом")

    coin = db.execute(
        "SELECT coin_id FROM coins WHERE coin_id = ?", (coin_id,)
    ).fetchone()
    if coin is None:
        raise ValueError(f"Неизвестный coin_id {coin_id}")

    history = pd.read_sql_query(PRICE_HISTORY, db, params=(coin_id,))
    prices = history["price_usd"].tolist()
    n_days = len(prices)
    max_trades = min(k, n_days // 2)
    if max_trades == 0:
        return 0.0

    unreachable = float("-inf")
    dp = [
        [[unreachable, unreachable] for _ in range(max_trades + 1)]
        for _ in range(n_days + 1)
    ]
    dp[0][0][0] = 0.0

    for day, price in enumerate(prices, start=1):
        previous = dp[day - 1]
        current = dp[day]

        for completed in range(max_trades + 1):
            cash, holding = previous[completed]

            if completed > 0:
                cash = max(cash, previous[completed - 1][1] + price)

            if completed < max_trades:
                holding = max(holding, previous[completed][0] - price)

            current[completed][0] = cash
            current[completed][1] = holding

    return max(state[0] for state in dp[n_days])
