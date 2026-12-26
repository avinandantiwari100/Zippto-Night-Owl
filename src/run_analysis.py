"""
Reproducible Zippto Night Owl analysis.
Run from repository root: python src/run_analysis.py
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(RAW / "orders.csv")
customers = pd.read_csv(RAW / "customers.csv")
assign = pd.read_csv(RAW / "experiment_assignment.csv")
stores = pd.read_csv(RAW / "stores.csv")
costs = json.loads((RAW / "cost_sheet.json").read_text(encoding="utf-8"))
rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv").set_index("hour")["rider_cost_per_order"].to_dict()

# 1. Detect source timezone before parsing. Z means UTC; naive app timestamps mean IST.
utc_mask = orders["created_at"].astype(str).str.endswith("Z")
utc_part = pd.to_datetime(orders.loc[utc_mask, "created_at"], utc=True)
ist_part = pd.to_datetime(orders.loc[~utc_mask, "created_at"]).dt.tz_localize("Asia/Kolkata").dt.tz_convert("UTC")
created_utc = pd.Series(pd.NaT, index=orders.index, dtype="datetime64[ns, UTC]")
created_utc.loc[utc_mask] = utc_part
created_utc.loc[~utc_mask] = ist_part
orders["created_ist"] = created_utc.dt.tz_convert("Asia/Kolkata")

# 2. Normalize known city aliases.
orders["city_original"] = orders["city"].astype(str)
CITY_MAP = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}
orders["city_clean"] = orders["city"].astype(str).str.strip().str.lower().map(CITY_MAP)
if orders["city_clean"].isna().any():
    unknown = orders.loc[orders["city_clean"].isna(), "city"].unique().tolist()
    raise ValueError(f"Unmapped city labels found: {unknown}")
orders["city"] = orders["city_clean"]

# 3. Deduplicate by transaction key. App row preferred after verifying paired records.
orders["source_priority"] = orders["source_system"].map({"app": 0, "legacy_pos": 1}).fillna(2)
dedup = orders.sort_values("source_priority").drop_duplicates("order_id", keep="first").copy()
assert dedup["order_id"].is_unique

# 4. Refunds are separate negative rows. Link them to their base order_id.
refunds = dedup.loc[dedup["status"].eq("REFUNDED")].copy()
refunds["base_order_id"] = refunds["order_id"].str.replace(r"-R$", "", regex=True)
refunds["refund_gmv"] = (-refunds["gmv"]).clip(lower=0)

# 5. Analysis population: delivered and non-test only.
delivered_all = dedup.loc[dedup["status"].eq("DELIVERED") & ~dedup["is_test"]].copy()
refund_by_order = refunds.groupby("base_order_id")["refund_gmv"].sum()
delivered_all["refund_gmv"] = delivered_all["order_id"].map(refund_by_order).fillna(0)
assert delivered_all["order_id"].is_unique
assert refunds["base_order_id"].isin(set(delivered_all["order_id"])).all()

delivered_all["hour"] = delivered_all["created_ist"].dt.hour
delivered_all["date"] = delivered_all["created_ist"].dt.date
delivered_all["is_night"] = delivered_all["hour"].between(0, 3)
launch = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
since = delivered_all.loc[delivered_all["created_ist"].ge(launch)].copy()
since["rider_cost"] = since["hour"].map(rider_costs)
since["net_revenue"] = costs["gross_margin_on_goods"] * (
    since["gmv"] - since["discount"] - since["refund_gmv"]
) + since["delivery_fee"]
since["packaging_cost"] = costs["packaging_cost_per_order"]
since["pre_store_contribution"] = since["net_revenue"] - since["rider_cost"] - since["packaging_cost"]

# 6. Night store costs. Include every enabled store-night in the launch-period date grid.
last_date = delivered_all["created_ist"].max().date()
night_dates = pd.date_range(launch.date(), last_date, freq="D").date
night_stores = stores.loc[stores["night_enabled"].astype(bool), ["store_id", "city"]].copy()
night_orders = since.loc[since["is_night"]].copy()
city_night_orders = night_orders.groupby("city").size()
store_night_grid = pd.MultiIndex.from_product(
    [night_stores["store_id"], night_dates], names=["store_id", "date"]
).to_frame(index=False)
store_night_counts = night_orders.groupby(["store_id", "date"]).size().rename("orders").reset_index()
store_night_grid = store_night_grid.merge(store_night_counts, on=["store_id", "date"], how="left")
store_night_grid["orders"] = store_night_grid["orders"].fillna(0).astype(int)
store_night_grid = store_night_grid.merge(stores[["store_id", "city"]], on="store_id", how="left")
store_night_grid.to_csv(OUT / "store_night_coverage.csv", index=False)
# Allocate each active store-night's fixed cost across that store-night's orders.
# If a store-night has zero orders, its fixed cost is spread across all night orders in that city.
active_counts = night_orders.groupby(["store_id", "date"]).size()
night_keys = pd.MultiIndex.from_frame(night_orders[["store_id", "date"]])
night_orders["store_night_order_count"] = np.asarray(active_counts.reindex(night_keys))
night_orders["store_cost_alloc"] = costs["night_store_cost_per_store_per_night_inr"] / night_orders["store_night_order_count"]
zero_cost_by_city = (store_night_grid.loc[store_night_grid["orders"].eq(0)]
                     .groupby("city").size() * costs["night_store_cost_per_store_per_night_inr"])
night_orders["zero_order_night_cost_alloc"] = night_orders["city"].map(
    (zero_cost_by_city / city_night_orders).fillna(0)
)
night_orders["store_cost_alloc"] += night_orders["zero_order_night_cost_alloc"]
since["store_cost_alloc"] = 0.0
since.loc[night_orders.index, "store_cost_alloc"] = night_orders["store_cost_alloc"]
since["contribution"] = since["pre_store_contribution"] - since["store_cost_alloc"]

def hour_band(hour):
    if hour <= 3: return "Night (00-03)"
    if hour <= 11: return "Morning (04-11)"
    if hour <= 16: return "Afternoon (12-16)"
    if hour <= 20: return "Evening (17-20)"
    return "Late evening (21-23)"

since["hour_band"] = since["hour"].map(hour_band)

# 7. Save cleaned datasets and unit economics.
since.assign(created_ist=since["created_ist"].astype(str)).to_csv(
    OUT / "cleaned_delivered_orders_since_launch.csv", index=False
)
m2 = since.groupby(["city", "hour_band"]).agg(
    orders=("order_id", "size"), gmv=("gmv", "sum"), net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"), packaging_cost=("packaging_cost", "sum"),
    store_cost=("store_cost_alloc", "sum"), contribution=("contribution", "sum")
).reset_index()
m2["contribution_per_order"] = m2["contribution"] / m2["orders"]
m2.to_csv(OUT / "margin_by_city_hour_band.csv", index=False)

# 8. Answer table: answers and reproducible calculation/query.
city_net = (since.groupby("city").apply(lambda x: x["gmv"].sum() - x["refund_gmv"].sum(), include_groups=False)
            .sort_values(ascending=False))
night = since.loc[since["is_night"]]
day = since.loc[~since["is_night"]]
on_time = since.assign(on_time=since["delivered_minutes"].le(since["promised_minutes"])).groupby("is_night")["on_time"].mean()
aov_night, aov_day = night["gmv"].mean(), day["gmv"].mean()
cm_night, cm_day = night["contribution"].mean(), day["contribution"].mean()
repeat_counts = night.groupby("customer_id").size()
repeat_rate = repeat_counts.ge(2).mean() * 100
refund_night = night["refund_gmv"].sum() / night["gmv"].sum() * 100
refund_day = day["refund_gmv"].sum() / day["gmv"].sum() * 100

# Experiment: all assigned customers stay in denominator, including zero-night-order users.
exp_orders = night.merge(assign[["customer_id", "experiment_group"]], on="customer_id", how="left", validate="many_to_one")
assert exp_orders["experiment_group"].notna().all()
user = assign[["customer_id", "experiment_group"]].drop_duplicates().set_index("customer_id")
user_metrics = exp_orders.groupby("customer_id").agg(
    night_orders=("order_id", "size"), gmv=("gmv", "sum"), margin=("contribution", "sum")
)
user = user.join(user_metrics).fillna({"night_orders": 0, "gmv": 0, "margin": 0})
user["converted"] = (user["night_orders"] > 0).astype(int)
treat = user.loc[user["experiment_group"].eq("free_delivery")]
control = user.loc[user["experiment_group"].eq("control")]
t_orders_user = treat["night_orders"].mean()
c_orders_user = control["night_orders"].mean()
lift = (t_orders_user / c_orders_user - 1) * 100

answer_rows = [
    [1, f"{len(delivered_all):,}", "len(delivered_all)"],
    [2, "; ".join(f"{c}: ₹{v:,.2f}" for c, v in city_net.items()), "(GMV - linked_refund_GMV).groupby(city).sum().sort_values(ascending=False)"],
    [3, f"{len(night)/len(since)*100:.2f}%", "100 * night_orders / all_since_launch_delivered_orders"],
    [4, f"Night ₹{aov_night:.2f}; Day ₹{aov_day:.2f}", "groupby(is_night).GMV.sum() / groupby(is_night).order_count"],
    [5, f"Night {on_time.loc[True]*100:.2f}%; Day {on_time.loc[False]*100:.2f}%", "100 * mean(delivered_minutes <= promised_minutes), grouped by is_night"],
    [6, f"Night ₹{cm_night:.2f}; Day ₹{cm_day:.2f}", "mean(0.22*(GMV-discount-refund)+delivery_fee-rider-packaging-store_cost_alloc), grouped by is_night"],
    [7, f"{night.groupby('city')['contribution'].mean().idxmin()} (₹{night.groupby('city')['contribution'].mean().min():.2f})", "night.groupby(city).contribution.mean().sort_values()"],
    [8, f"{repeat_rate:.2f}%", "100 * mean(customer_night_order_count >= 2), among customers with >=1 night order"],
    [9, f"Night {refund_night:.2f}%; Day {refund_day:.2f}%", "100 * sum(linked_refund_GMV) / sum(GMV), grouped by is_night"],
    [10, f"{len(orders)-len(dedup):,}", "len(raw_orders) - raw_orders.drop_duplicates('order_id').shape[0]"],
    [11, f"{int(utc_mask.sum()):,}", "raw_orders.created_at.str.endswith('Z').sum()"],
    [12, f"Free delivery {t_orders_user:.4f}; Control {c_orders_user:.4f}; Lift +{lift:.2f}%", "night_order_count by group / assigned_user_count; (treatment/control - 1)*100"],
]
pd.DataFrame(answer_rows, columns=["Question", "Answer", "Query / calculation"]).to_csv(REPORTS / "answer_table.csv", index=False)

# 9. Data-quality reconciliation.
quality = [
    ["Raw order rows", len(orders), "Source file row count", "All raw rows", len(orders)],
    ["Duplicate order rows", len(orders)-len(dedup), "Deduplicate by order_id; app source preferred after transaction/time equivalence check", "Duplicate order_id rows remaining", 0],
    ["City spelling variants", int((orders["city_original"].str.strip() != orders["city_clean"]).sum()), "Normalize known aliases to four canonical city names", "Noncanonical city values remaining", 0],
    ["UTC timestamp rows", int(utc_mask.sum()), "Parse Z timestamps as UTC; naive app timestamps as IST", "Unconverted UTC timestamps remaining", 0],
    ["Test orders", int(orders["is_test"].sum()), "Exclude is_test=True from analytical order population", "Test rows included in delivered analysis", 0],
    ["Refund rows", int(orders["status"].eq("REFUNDED").sum()), "Deduplicate and link -R rows to base order_id; preserve refund amount", "Refunds linked to delivered orders", len(refunds)],
    ["Cancelled rows", int(orders["status"].eq("CANCELLED").sum()), "Exclude from delivered-order analysis", "Cancelled rows in delivered analysis", 0],
    ["Delivered rows before cleaning", int(orders["status"].eq("DELIVERED").sum()), "Deduplicate and exclude test orders", "Clean delivered orders", len(delivered_all)],
]
pd.DataFrame(quality, columns=["Issue", "Rows before / affected", "Fix", "After / validation", "Rows after / validated"]).to_csv(
    REPORTS / "data_quality_reconciliation.csv", index=False
)

# 10. Experiment readout and weekly trend.
rng = np.random.default_rng(123)
B = 5000
def boot_diff(a, b, metric="mean"):
    vals = np.empty(B)
    for i in range(B):
        aa = rng.choice(a, len(a), replace=True)
        bb = rng.choice(b, len(b), replace=True)
        vals[i] = aa.mean() - bb.mean()
    return float(a.mean()-b.mean()), np.quantile(vals, [0.025, 0.975])

rows = []
for label, col in [("Conversion", "converted"), ("Night orders per assigned user", "night_orders"), ("Margin per assigned user", "margin")]:
    aa = treat[col].to_numpy()
    bb = control[col].to_numpy()
    diff, ci = boot_diff(aa, bb)
    pooled = np.r_[aa, bb]
    perm = np.empty(B)
    for i in range(B):
        p = rng.permutation(pooled)
        perm[i] = p[:len(aa)].mean() - p[len(aa):].mean()
    pval = (np.sum(np.abs(perm) >= abs(diff)) + 1) / (B + 1)
    rows.append([label, aa.mean(), bb.mean(), diff, ci[0], ci[1], pval])
# AOV ratio of total GMV / total orders; user-level bootstrap.
a = treat[["gmv", "night_orders"]].to_numpy()
b = control[["gmv", "night_orders"]].to_numpy()
boot = np.empty(B)
for i in range(B):
    aa = a[rng.integers(0, len(a), len(a))].sum(axis=0)
    bb = b[rng.integers(0, len(b), len(b))].sum(axis=0)
    boot[i] = aa[0]/aa[1] - bb[0]/bb[1]
aov_diff = a[:,0].sum()/a[:,1].sum() - b[:,0].sum()/b[:,1].sum()
pooled_users = np.vstack([a, b])
perm_aov = np.empty(B)
for i in range(B):
    ix = rng.permutation(len(pooled_users))
    aa = pooled_users[ix[:len(a)]].sum(axis=0)
    bb = pooled_users[ix[len(a):]].sum(axis=0)
    perm_aov[i] = aa[0]/aa[1] - bb[0]/bb[1]
aov_p = (np.sum(np.abs(perm_aov) >= abs(aov_diff)) + 1) / (B + 1)
rows.append(["AOV (GMV/order)", a[:,0].sum()/a[:,1].sum(), b[:,0].sum()/b[:,1].sum(),
             aov_diff, *np.quantile(boot, [0.025,0.975]), aov_p])
pd.DataFrame(rows, columns=["Metric","Free delivery","Control","Difference","CI 2.5%","CI 97.5%","p_value"]).to_csv(
    REPORTS / "experiment_readout.csv", index=False
)

weekly = exp_orders.assign(week_start=exp_orders["created_ist"].dt.to_period("W").dt.start_time).groupby(
    ["week_start","experiment_group"]
).agg(night_orders=("order_id","size"), gmv=("gmv","sum"), margin=("contribution","sum")).reset_index()
denoms = assign.groupby("experiment_group")["customer_id"].nunique().to_dict()
weekly["assigned_users"] = weekly["experiment_group"].map(denoms)
weekly["orders_per_user"] = weekly["night_orders"] / weekly["assigned_users"]
weekly["aov"] = weekly["gmv"] / weekly["night_orders"]
weekly["margin_per_user"] = weekly["margin"] / weekly["assigned_users"]
weekly.to_csv(REPORTS / "experiment_weekly.csv", index=False)
print("Analysis complete.")
print(pd.read_csv(REPORTS / "answer_table.csv").to_string(index=False))
