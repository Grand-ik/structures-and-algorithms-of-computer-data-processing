"""
pandas-часть
"""

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure


def analyze(
    db: sqlite3.Connection, top_coins: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.Series]:
    """Analyze method"""
    coins = pd.read_sql_query("SELECT coin_id, symbol FROM coins", db)
    prices = pd.read_sql_query(
        "SELECT coin_id, date, price_usd, volume_usd FROM prices",
        db,
        parse_dates=["date"],
    )
    for column in ("price_usd", "volume_usd"):
        prices[column] = pd.to_numeric(prices[column])

    # TODO
    # daily
    daily = prices.merge(coins, on="coin_id").sort_values(["coin_id", "date"])

    by_coin = daily.groupby("coin_id", sort=False)
    previous_price = by_coin["price_usd"].shift()
    date_gap = by_coin["date"].diff()

    valid_return = (
        date_gap.eq(pd.Timedelta(days=1))
        & daily["price_usd"].notna()
        & previous_price.notna()
    )
    daily["daily_return"] = (
        daily["price_usd"].div(previous_price).sub(1).where(valid_return)
    )

    # averages
    averages = (
        daily.groupby("symbol")
        .agg(
            mean_daily_return=("daily_return", "mean"),
            observations=("daily_return", "count"),
        )
        .reindex(coins["symbol"])
    )
    averages["observations"] = averages["observations"].fillna(0).astype(int)

    returns_by_date = daily.pivot(
        index="date", columns="symbol", values="daily_return"
    ).reindex(columns=coins["symbol"])

    # correlations
    correlations = returns_by_date.corr()

    # volumes
    top_mask = daily["coin_id"].isin(top_coins["coin_id"])
    volumes = (
        daily.loc[top_mask]
        .groupby("symbol")["volume_usd"]
        .sum(min_count=1)
        .reindex(top_coins["symbol"])
    )
    return daily, averages, correlations, volumes


def save_figure(fig: Figure, path: Path) -> None:
    """Safe figure"""
    try:
        fig.tight_layout()
        fig.savefig(path, dpi=150)
    finally:
        plt.close(fig)


def plot_report(
    daily: pd.DataFrame,
    top_coins: pd.DataFrame,
    volumes: pd.Series,
    report_dir: Path,
) -> None:
    """Plot report"""
    report_dir.mkdir(parents=True, exist_ok=True)

    # TODO
    # bar - суммарный объём торгов за весь период
    fig, ax = plt.subplots(figsize=(7, 4))
    known_volumes = volumes.dropna()
    ax.bar(known_volumes.index, known_volumes.to_numpy())
    ax.set(xlabel="Монета", ylabel="Суммарный объём, USD")
    ax.grid(True, alpha=0.3)
    save_figure(fig, report_dir / "volumes_top3.png")

    # hist - дневной доходности
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(daily["daily_return"].dropna().mul(100), bins=20)
    ax.set(xlabel="Дневная доходность, %", ylabel="Число наблюдений")
    ax.grid(True, alpha=0.3)
    save_figure(fig, report_dir / "daily_returns.png")

    # subplots — prices (цены трёх коинов по датам) vs volumes
    fig, (price_ax, volume_ax) = plt.subplots(2, 1, sharex=True, figsize=(9, 6))
    for symbol in top_coins["symbol"]:
        quotes = daily.loc[daily["symbol"].eq(symbol)]
        price_ax.plot(quotes["date"], quotes["price_usd"], label=symbol)
        volume_ax.plot(quotes["date"], quotes["volume_usd"], label=symbol)

    price_ax.set(ylabel="Цена, USD")
    price_ax.legend()
    price_ax.grid(True, alpha=0.3)
    volume_ax.set(xlabel="Дата", ylabel="Дневной объём, USD")
    volume_ax.legend()
    volume_ax.grid(True, alpha=0.3)
    plt.setp(volume_ax.get_xticklabels(), rotation=30, ha="right")
    save_figure(fig, report_dir / "price_and_volume.png")
