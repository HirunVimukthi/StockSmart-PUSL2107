
"""Generate 7-day per-SKU demand forecasts using historical sales data."""

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "sample_sales.csv"


def predict_next_7_days():
    sales = pd.read_csv(DATA_FILE, parse_dates=["date"])

    sales["day_index"] = (
        sales["date"] - sales["date"].min()
    ).dt.days

    forecasts = {}

    for sku, sku_sales in sales.groupby("sku"):
        sku_sales = sku_sales.sort_values("date")

        model = LinearRegression()

        model.fit(
            sku_sales[["day_index"]],
            sku_sales["units_sold"]
        )

        start = sku_sales["day_index"].max() + 1

        future_days = pd.DataFrame({
            "day_index": range(start, start + 7)
        })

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