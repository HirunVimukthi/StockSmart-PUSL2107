"""Stock movement anomaly detection helpers."""


STOCK_REDUCTION_ANOMALY_THRESHOLD = 20


def is_stock_reduction_anomaly(qty_change: int) -> bool:
    """Return whether one stock action reduces inventory by more than 20 units."""
    return qty_change < -STOCK_REDUCTION_ANOMALY_THRESHOLD
