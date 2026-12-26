from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"

st.set_page_config(page_title="Zippto Night Owl", page_icon="🦉", layout="wide")
st.title("🦉 Zippto Night Owl — Business Performance Dashboard")
st.caption("Cleaned, delivered, non-test orders. Night = 00:00–03:59 IST. Launch period starts 28 Sep 2026.")

@st.cache_data
def load_data():
    df = pd.read_csv(DATA / "cleaned_delivered_orders_since_launch.csv")
    df["created_ist"] = pd.to_datetime(df["created_ist"])
    df["week"] = df["created_ist"].dt.tz_localize(None).dt.to_period("W").apply(lambda p: p.start_time.strftime("%Y-%m-%d"))
    assignment = pd.read_csv(RAW / "experiment_assignment.csv")
    df = df.merge(assignment[["customer_id", "experiment_group"]], on="customer_id", how="left")
    df["hour_band"] = df["hour_band"].fillna("Unknown")
    return df

df = load_data()
city_opts = sorted(df["city"].dropna().unique())
hour_opts = ["Night (00-03)", "Morning (04-11)", "Afternoon (12-16)", "Evening (17-20)", "Late evening (21-23)"]
week_opts = sorted(df["week"].dropna().unique())
group_opts = sorted(df["experiment_group"].dropna().unique())

with st.sidebar:
    st.header("Filters")
    cities = st.multiselect("City", city_opts, default=city_opts)
    bands = st.multiselect("Hour band", hour_opts, default=hour_opts)
    weeks = st.multiselect("Week starting", week_opts, default=week_opts)
    groups = st.multiselect("Experiment group", group_opts, default=group_opts)
    st.caption("Filters apply to the KPI cards, charts and drill-down table.")

f = df[
    df["city"].isin(cities)
    & df["hour_band"].isin(bands)
    & df["week"].isin(weeks)
    & df["experiment_group"].isin(groups)
].copy()

if f.empty:
    st.warning("No rows match the selected filters.")
    st.stop()

orders = len(f)
gmv = f["gmv"].sum()
aov = gmv / orders
margin_total = f["contribution"].sum()
margin_order = margin_total / orders
on_time = (f["delivered_minutes"] <= f["promised_minutes"]).mean() * 100
night_f = f[f["is_night"].astype(bool)]
if len(night_f):
    counts = night_f.groupby("customer_id").size()
    repeat = counts.ge(2).mean() * 100
else:
    repeat = 0.0

k1,k2,k3,k4,k5,k6 = st.columns(6)
k1.metric("Delivered orders", f"{orders:,}")
k2.metric("GMV", f"₹{gmv:,.0f}")
k3.metric("AOV", f"₹{aov:,.2f}")
k4.metric("Contribution / order", f"₹{margin_order:,.2f}")
k5.metric("Repeat rate (night)", f"{repeat:.2f}%")
k6.metric("On-time", f"{on_time:.2f}%")

st.divider()
left,right = st.columns(2)
with left:
    by_week = f.groupby("week").agg(orders=("order_id","size"), contribution=("contribution","sum")).reset_index()
    fig = px.line(by_week, x="week", y="orders", markers=True, title="Delivered orders by week")
    st.plotly_chart(fig, use_container_width=True)
with right:
    by_band = f.groupby("hour_band").agg(orders=("order_id","size"), margin=("contribution","sum")).reset_index()
    by_band["margin_per_order"] = by_band["margin"] / by_band["orders"]
    fig = px.bar(by_band, x="hour_band", y="margin_per_order", color="margin_per_order",
                 title="Contribution margin per order by hour band")
    st.plotly_chart(fig, use_container_width=True)

left,right = st.columns(2)
with left:
    by_city = f.groupby("city").agg(orders=("order_id","size"), margin=("contribution","sum")).reset_index()
    by_city["margin_per_order"] = by_city["margin"] / by_city["orders"]
    fig = px.bar(by_city.sort_values("margin_per_order"), x="city", y="margin_per_order",
                 title="Contribution margin per order by city")
    st.plotly_chart(fig, use_container_width=True)
with right:
    exp = f.groupby("experiment_group").agg(orders=("order_id","size"), gmv=("gmv","sum")).reset_index()
    exp["aov"] = exp["gmv"] / exp["orders"]
    fig = px.bar(exp, x="experiment_group", y="aov", title="AOV by experiment group")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Order-level drill-down")
show_cols = ["order_id","created_ist","city","customer_id","store_id","rider_id","hour","hour_band",
             "gmv","discount","refund_gmv","delivery_fee","rider_cost","packaging_cost",
             "store_cost_alloc","contribution","promised_minutes","delivered_minutes","experiment_group"]
st.dataframe(f[show_cols].sort_values("created_ist", ascending=False), use_container_width=True, hide_index=True)
st.download_button("Download filtered rows as CSV", f[show_cols].to_csv(index=False).encode("utf-8"),
                   file_name="zippto_filtered_orders.csv", mime="text/csv")
