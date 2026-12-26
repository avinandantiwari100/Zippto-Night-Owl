from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

orders = pd.read_csv(DATA / "cleaned_delivered_orders_since_launch.csv")
orders["created_ist"] = pd.to_datetime(orders["created_ist"])
assign = pd.read_csv(RAW / "experiment_assignment.csv")

# Bonus 1: Compare day activity of customers with >=1 night order vs those with none.
users = assign[["customer_id"]].drop_duplicates().set_index("customer_id")
night_users = set(orders.loc[orders["is_night"].astype(bool), "customer_id"])
day = orders.loc[~orders["is_night"].astype(bool)]
day_metrics = day.groupby("customer_id").agg(day_orders=("order_id", "size"), day_gmv=("gmv", "sum"))
users = users.join(day_metrics).fillna({"day_orders": 0, "day_gmv": 0})
users["night_user"] = users.index.isin(night_users)
cohort = users.groupby("night_user").agg(
    assigned_users=("day_orders", "size"),
    day_orders=("day_orders", "sum"),
    day_orders_per_user=("day_orders", "mean"),
    day_conversion=("day_orders", lambda s: (s > 0).mean() * 100),
)
cohort["day_aov"] = [
    (g["day_gmv"].sum() / g.loc[g["day_orders"] > 0, "day_orders"].sum())
    if g.loc[g["day_orders"] > 0, "day_orders"].sum() else np.nan
    for _, g in users.groupby("night_user")
]
cohort.to_csv(REPORTS / "bonus_day_behavior.csv")

# Bonus 2: Four-week linear trend forecast from the eight observed launch weeks.
night = orders.loc[orders["is_night"].astype(bool)].copy()
night["week_start"] = night["created_ist"].dt.tz_localize(None).dt.to_period("W").apply(lambda p: p.start_time)
weekly = night.groupby("week_start").size().reset_index(name="night_orders").sort_values("week_start")
x = np.arange(len(weekly), dtype=float)
slope, intercept = np.polyfit(x, weekly["night_orders"].to_numpy(), 1)
future_x = np.arange(len(weekly), len(weekly) + 4, dtype=float)
forecast = np.maximum(0, intercept + slope * future_x)
future_dates = pd.date_range(weekly["week_start"].max() + pd.Timedelta(days=7), periods=4, freq="7D")
pd.DataFrame({
    "week_start": future_dates,
    "forecast_night_orders": np.round(forecast).astype(int),
    "method": "OLS linear trend on 8 weekly launch observations"
}).to_csv(REPORTS / "bonus_4_week_forecast.csv", index=False)
print(cohort)
print(pd.read_csv(REPORTS / "bonus_4_week_forecast.csv"))
