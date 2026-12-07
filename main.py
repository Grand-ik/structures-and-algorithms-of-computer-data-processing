"""Main module"""

import sqlite3
from contextlib import closing

import pandas as pd

from src.algorithm import best_trade
from src.analysis import analyze, plot_report
from src.config import get_settings
from src.db.db import load_database
from src.db.queries import (
    COINS_WITH_ENOUGH_PRICES,
    LATEST_DATE_COVERAGE,
    MISSING_QUOTES,
    TOP_COINS,
)


def main() -> None:
    """Main function"""
    settings = get_settings()

    try:
        db = load_database(settings.coins_path, settings.prices_path)
    except FileNotFoundError as exc:
        raise SystemExit(f"CSV-файл не найден — {exc.filename}") from exc
    except ValueError as exc:
        raise SystemExit(f"Ошибка чтения CSV — {exc}") from exc
    except sqlite3.IntegrityError as exc:
        raise SystemExit(f"Нарушение ограничений SQLite — {exc}") from exc

    with closing(db):
        # Calculate metrics
        top_coins = pd.read_sql_query(TOP_COINS, db, params=(3,))
        coverage = pd.read_sql_query(COINS_WITH_ENOUGH_PRICES, db, params=(2,))
        missing = pd.read_sql_query(MISSING_QUOTES, db)
        latest = pd.read_sql_query(LATEST_DATE_COVERAGE, db)

        # Calculate best trade
        coin = top_coins.iloc[0]
        profit = best_trade(db, int(coin["coin_id"]), settings.k)

        # Calculate data for plots
        daily, averages, correlations, volumes = analyze(db, top_coins)

    # Print best trade
    print("Монеты с двумя и более известными ценами")
    print(coverage.to_string(index=False), end="\n\n")
    print("Котировки с пропусками")
    print(
        missing.to_string(index=False) if not missing.empty else "Нет",
        end="\n\n",
    )
    print("Покрытие на последнюю дату набора")
    print(latest.to_string(index=False), end="\n\n")

    # Print data of plots and draw plots
    print("Средняя дневная доходность в долях и число наблюдений")
    print(averages.round(6).to_string(), end="\n\n")
    print("Корреляции дневных доходностей")
    print(correlations.round(3).to_string(), end="\n\n")
    print("Суммарные объёмы топ-3, USD")
    print(volumes.to_string(), end="\n\n")
    print(
        f"{coin['symbol']}, до {settings.k} сделок — прибыль {profit:,.2f} USD"
    )
    plot_report(daily, top_coins, volumes, settings.report_dir)


if __name__ == "__main__":
    main()
