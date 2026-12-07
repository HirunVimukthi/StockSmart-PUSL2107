
"""Generate 7-day per-SKU demand forecasts using historical sales data."""

from datetime import date
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "sample_sales.csv"


def predict_next_7_days():
    try:
        sales = pd.read_csv(DATA_FILE, parse_dates=["date"])
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return {}
    if sales.empty:
        return {}

    sales["day_index"] = (
        sales["date"] - sales["date"].min()
    ).dt.days
    sales["is_weekend"] = sales["is_weekend"].astype(int)
    sales = pd.get_dummies(sales, columns=["day_of_week"], dtype=int)
    feature_columns = [
        "day_index",
        "is_weekend",
        "rainfall_mm",
        *[column for column in sales if column.startswith("day_of_week_")],
    ]

    forecasts = {}

    for sku, sku_sales in sales.groupby("sku"):
        sku_sales = sku_sales.sort_values("date")

        model = LinearRegression()
        model.fit(sku_sales[feature_columns], sku_sales["units_sold"])

        future_dates = pd.date_range(start=date.today(), periods=7)
        future_days = pd.DataFrame({
            "date": future_dates,
            "day_index": (future_dates - sales["date"].min()).days,
            "is_weekend": (future_dates.day_of_week >= 5).astype(int),
            "rainfall_mm": sku_sales["rainfall_mm"].mean(),
        })
        future_days = future_days.join(
            pd.get_dummies(
                future_days["date"].dt.day_name(),
                prefix="day_of_week",
                dtype=int,
            )
        ).reindex(columns=feature_columns, fill_value=0)

        predicted = (
            model.predict(future_days)
            .clip(min=0)
            .round()
            .astype(int)
        )

        forecasts[sku] = [
            int(value) for value in predicted
        ]

    return forecasts


if __name__ == "__main__":
    print("7-day demand forecast")

    for sku, demand in predict_next_7_days().items():
        print(f"{sku}: {demand}")