import streamlit as st
import pandas as pd
import plotly.express as px

# Page settings and header
st.set_page_config(page_title="Sales Dashboard", layout="wide")
st.title("Sales Dashboard")
st.caption("Upload your CSV/Excel file and get instant sales insights")

# File upload in sidebar
st.sidebar.header("Upload Data")
uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

# Check whether user uploaded a file
if uploaded_file is not None:
    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    st.sidebar.success(f"File loaded: {uploaded_file.name}")
else:
    # Default sample data when no file is uploaded
    st.sidebar.info("Using sample data. Upload your file above to replace it.")
    df = pd.DataFrame({
        "Bulan": [
            "January", "January", "January",
            "February", "February", "February",
            "March", "March", "March",
            "April", "April", "April",
        ],
        "Produk": [
            "Coffee", "Tea", "Cake",
            "Coffee", "Tea", "Cake",
            "Coffee", "Tea", "Cake",
            "Coffee", "Tea", "Cake",
        ],
        "Penjualan": [
            1200000, 900000, 600000,
            1500000, 1000000, 800000,
            1350000, 1150000, 900000,
            1800000, 1200000, 1100000,
        ],
    })

# Product filter in sidebar (options loaded dynamically from column Produk)
daftar_produk = df["Produk"].dropna().unique().tolist()
produk_terpilih = st.sidebar.multiselect(
    "Filter Product",
    options=daftar_produk,
    default=daftar_produk
)

# Show warning and stop if no product is selected
if not produk_terpilih:
    st.warning("Please select at least 1 product")
    st.stop()

# Filter data based on selected products
df_filtered = df[df["Produk"].isin(produk_terpilih)]

# Calculate 3 KPIs from filtered data
total_penjualan = df_filtered["Penjualan"].sum()
rata_penjualan = df_filtered["Penjualan"].mean()
penjualan_tertinggi = df_filtered["Penjualan"].max()

# Display 3 KPIs side by side in USD format
col1, col2, col3 = st.columns(3)
col1.metric("Total Sales", f"${total_penjualan:,.0f}")
col2.metric("Average Sales", f"${rata_penjualan:,.0f}")
col3.metric("Highest Sales", f"${penjualan_tertinggi:,.0f}")

# Bar chart: Sales by Month colored by Product
st.subheader("Sales by Month")
df_grafik = df_filtered.groupby(["Bulan", "Produk"], as_index=False, sort=False)["Penjualan"].sum()
fig = px.bar(
    df_grafik,
    x="Bulan",
    y="Penjualan",
    color="Produk",
    barmode="group",
    title="Sales by Month by Product",
    labels={
        "Bulan": "Month",
        "Penjualan": "Sales ($)",
        "Produk": "Product",
    }
)
fig.update_yaxes(tickprefix="$", tickformat=",.0f")
st.plotly_chart(fig, use_container_width=True)

# Side-by-side charts: Sales Trend (line) and Sales by Product (donut)
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    df_trend = df_filtered.groupby("Bulan", as_index=False, sort=False)["Penjualan"].sum()
    urutan_bulan = df_trend["Bulan"].tolist()
    fig_trend = px.line(
        df_trend,
        x="Bulan",
        y="Penjualan",
        markers=True,
        title="Sales Trend",
        category_orders={"Bulan": urutan_bulan},
        labels={
            "Bulan": "Month",
            "Penjualan": "Sales ($)",
        }
    )
    fig_trend.update_yaxes(tickprefix="$", tickformat=",.0f")
    st.plotly_chart(fig_trend, use_container_width=True)

with chart_col2:
    df_product = df_filtered.groupby("Produk", as_index=False, sort=False)["Penjualan"].sum()
    fig_donut = px.pie(
        df_product,
        names="Produk",
        values="Penjualan",
        hole=0.4,
        title="Sales by Product",
        labels={
            "Produk": "Product",
            "Penjualan": "Sales ($)",
        }
    )
    fig_donut.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="%{label}<br>Sales: $%{value:,.0f}<br>%{percent}<extra></extra>"
    )
    st.plotly_chart(fig_donut, use_container_width=True)

# Raw data table at the bottom
st.subheader("Raw Data")
st.dataframe(
    df_filtered,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Bulan": "Month",
        "Produk": "Product",
        "Penjualan": "Sales",
    }
)