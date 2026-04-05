import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="E-commerce Dashboard", layout="wide")

# ---------------- TITLE ----------------
st.title("📊 E-commerce Dashboard")

# ---------------- LOAD DATA ----------------
try:
    df = pd.read_csv("./data/processed/merged_data.csv")
    st.success("Data loaded successfully ✅")
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# ---------------- DATA PREPROCESSING ----------------
df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'], errors='coerce')
df['order_delivered_customer_date'] = pd.to_datetime(df['order_delivered_customer_date'], errors='coerce')

df['month'] = df['order_purchase_timestamp'].dt.strftime('%Y-%m')

df['delivery_time'] = (
    df['order_delivered_customer_date'] - df['order_purchase_timestamp']
).dt.days

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("🔍 Filters")

# Order Status Filter
selected_status = st.sidebar.multiselect(
    "Select Order Status",
    options=df['order_status'].dropna().unique(),
    default=df['order_status'].dropna().unique()
)

df = df[df['order_status'].isin(selected_status)]

# Date Filter
min_date = df['order_purchase_timestamp'].min()
max_date = df['order_purchase_timestamp'].max()

start_date, end_date = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date]
)

df = df[
    (df['order_purchase_timestamp'] >= pd.to_datetime(start_date)) &
    (df['order_purchase_timestamp'] <= pd.to_datetime(end_date))
]

# ---------------- KPIs ----------------
total_revenue = df.groupby('order_id')['payment_value'].first().sum()
total_orders = df['order_id'].nunique()
aov = total_revenue / total_orders if total_orders != 0 else 0

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Revenue", f"{total_revenue:,.0f}")
col2.metric("📦 Total Orders", total_orders)
col3.metric("📊 AOV", f"{aov:.2f}")

# ---------------- REVENUE OVER TIME ----------------
st.subheader("📈 Revenue Over Time")

revenue_trend = df.groupby('month')['payment_value'].sum().sort_index()

fig, ax = plt.subplots()
revenue_trend.plot(ax=ax)
plt.xticks(rotation=45)

st.pyplot(fig)

# ---------------- ORDER STATUS ----------------
st.subheader("📦 Order Status Distribution")

status_count = df['order_status'].value_counts()

fig2, ax2 = plt.subplots()
status_count.plot(kind='bar', ax=ax2)

st.pyplot(fig2)

# ---------------- DELIVERY TIME ----------------
st.subheader("🚚 Delivery Time Distribution")

delivery_data = df['delivery_time'].dropna()

fig3, ax3 = plt.subplots()
delivery_data.hist(bins=30, ax=ax3)

st.pyplot(fig3)

# ---------------- DATA PREVIEW ----------------
st.subheader("📄 Data Preview")
st.dataframe(df.head())