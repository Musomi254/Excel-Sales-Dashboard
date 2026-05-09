from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DATA_FILE = Path("supermarkt_sales.xlsx")

st.set_page_config(
    page_title="Supermarket Business Dashboard",
    page_icon="bar_chart",
    layout="wide",
)


@st.cache_data
def load_sales_data() -> pd.DataFrame:
    df = pd.read_excel(
        DATA_FILE,
        engine="openpyxl",
        sheet_name="Sales",
        skiprows=3,
        usecols="B:R",
        nrows=1000,
    )

    df.columns = [column.strip().replace(" ", "_") for column in df.columns]
    df["Date"] = pd.to_datetime(df["Date"])
    df["Time"] = pd.to_datetime(df["Time"].astype(str), format="%H:%M:%S", errors="coerce")
    df["Hour"] = df["Time"].dt.hour
    df["Day"] = df["Date"].dt.day_name()
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Revenue_per_item"] = df["Total"] / df["Quantity"]
    return df


def money(value: float) -> str:
    return f"${value:,.0f}"


def percent(value: float) -> str:
    return f"{value:.1f}%"


def metric_delta(current: float, benchmark: float, formatter=money) -> str:
    delta = current - benchmark
    sign = "+" if delta >= 0 else "-"
    return f"{sign}{formatter(abs(delta))} vs avg"


def summarize_top_bottom(
    frame: pd.DataFrame,
    group_col: str,
    value_col: str,
    label: str,
    formatter=money,
    higher_is_better: bool = True,
) -> str:
    if frame.empty:
        return "No data matches the current filters."

    grouped = frame.groupby(group_col, as_index=False)[value_col].sum()
    top = grouped.sort_values(value_col, ascending=not higher_is_better).iloc[0]
    bottom = grouped.sort_values(value_col, ascending=higher_is_better).iloc[0]
    spread = top[value_col] - bottom[value_col]

    return (
        f"{top[group_col]} leads {label} at {formatter(top[value_col])}. "
        f"{bottom[group_col]} is lowest at {formatter(bottom[value_col])}, "
        f"a gap of {formatter(abs(spread))}."
    )


def render_metric_card(label: str, value: str, help_text: str | None = None) -> None:
    st.metric(label=label, value=value, help=help_text)


def filtered_data(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")

    date_range = st.sidebar.date_input(
        "Date range",
        value=(df["Date"].min().date(), df["Date"].max().date()),
        min_value=df["Date"].min().date(),
        max_value=df["Date"].max().date(),
    )

    cities = st.sidebar.multiselect("City", sorted(df["City"].unique()), default=sorted(df["City"].unique()))
    product_lines = st.sidebar.multiselect(
        "Product line",
        sorted(df["Product_line"].unique()),
        default=sorted(df["Product_line"].unique()),
    )
    customer_types = st.sidebar.multiselect(
        "Customer type",
        sorted(df["Customer_type"].unique()),
        default=sorted(df["Customer_type"].unique()),
    )
    genders = st.sidebar.multiselect("Gender", sorted(df["Gender"].unique()), default=sorted(df["Gender"].unique()))
    payments = st.sidebar.multiselect(
        "Payment",
        sorted(df["Payment"].unique()),
        default=sorted(df["Payment"].unique()),
    )

    if len(date_range) == 2:
        start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    else:
        start_date = end_date = pd.to_datetime(date_range[0])

    return df[
        (df["Date"].between(start_date, end_date))
        & (df["City"].isin(cities))
        & (df["Product_line"].isin(product_lines))
        & (df["Customer_type"].isin(customer_types))
        & (df["Gender"].isin(genders))
        & (df["Payment"].isin(payments))
    ]


def build_question_answer(question: str, frame: pd.DataFrame) -> str:
    if frame.empty:
        return "No data matches the current filters. Broaden the filters to generate an answer."

    if question == "Where are we making the most money?":
        return summarize_top_bottom(frame, "City", "Total", "revenue")

    if question == "Which products should we prioritize?":
        product = (
            frame.groupby("Product_line", as_index=False)
            .agg(Total=("Total", "sum"), Gross_income=("gross_income", "sum"), Rating=("Rating", "mean"))
            .sort_values(["Gross_income", "Rating"], ascending=False)
            .iloc[0]
        )
        return (
            f"{product['Product_line']} is the strongest priority: "
            f"{money(product['Total'])} revenue, {money(product['Gross_income'])} gross income, "
            f"and {product['Rating']:.1f} average rating."
        )

    if question == "When should staffing be strongest?":
        peak = frame.groupby("Hour", as_index=False)["Total"].sum().sort_values("Total", ascending=False).iloc[0]
        transactions = frame.groupby("Hour", as_index=False)["Invoice_ID"].count().sort_values("Invoice_ID", ascending=False).iloc[0]
        return (
            f"Revenue peaks at {int(peak['Hour']):02d}:00 with {money(peak['Total'])}. "
            f"Transaction volume is highest at {int(transactions['Hour']):02d}:00 "
            f"with {int(transactions['Invoice_ID'])} receipts."
        )

    if question == "Are members more valuable than normal customers?":
        customer_value = (
            frame.groupby("Customer_type", as_index=False)
            .agg(Revenue=("Total", "sum"), Avg_basket=("Total", "mean"), Transactions=("Invoice_ID", "count"))
            .sort_values("Avg_basket", ascending=False)
        )
        leader = customer_value.iloc[0]
        return (
            f"{leader['Customer_type']} customers have the highest average basket at "
            f"{money(leader['Avg_basket'])} across {int(leader['Transactions'])} transactions."
        )

    if question == "Where is customer experience weakest?":
        ratings = (
            frame.groupby(["City", "Product_line"], as_index=False)
            .agg(Rating=("Rating", "mean"), Transactions=("Invoice_ID", "count"))
            .query("Transactions >= 3")
            .sort_values("Rating")
        )
        weak = ratings.iloc[0]
        return (
            f"The weakest rated pocket is {weak['Product_line']} in {weak['City']} "
            f"at {weak['Rating']:.1f} stars across {int(weak['Transactions'])} transactions."
        )

    payment = frame.groupby("Payment", as_index=False)["Total"].sum().sort_values("Total", ascending=False).iloc[0]
    return f"{payment['Payment']} is the leading payment method, representing {money(payment['Total'])} in revenue."


df = load_sales_data()
selection = filtered_data(df)

st.title("Supermarket Business Dashboard")
st.caption("Interactive answers for sales, profitability, customers, operations, and customer experience.")

if selection.empty:
    st.warning("No sales match the current filters. Adjust the sidebar to continue.")
    st.stop()

total_sales = selection["Total"].sum()
gross_income = selection["gross_income"].sum()
transactions = selection["Invoice_ID"].nunique()
avg_basket = selection["Total"].mean()
avg_rating = selection["Rating"].mean()
units_sold = selection["Quantity"].sum()

all_avg_basket = df["Total"].mean()
all_avg_rating = df["Rating"].mean()

kpi_cols = st.columns(6)
with kpi_cols[0]:
    render_metric_card("Revenue", money(total_sales), "Gross sales after tax")
with kpi_cols[1]:
    render_metric_card("Gross income", money(gross_income), "Sum of gross income")
with kpi_cols[2]:
    render_metric_card("Transactions", f"{transactions:,}", "Unique invoices")
with kpi_cols[3]:
    st.metric("Avg basket", money(avg_basket), metric_delta(avg_basket, all_avg_basket))
with kpi_cols[4]:
    st.metric("Units sold", f"{int(units_sold):,}")
with kpi_cols[5]:
    st.metric("Avg rating", f"{avg_rating:.1f}", f"{avg_rating - all_avg_rating:+.1f} vs avg")

st.divider()

question = st.selectbox(
    "Ask a business question",
    [
        "Where are we making the most money?",
        "Which products should we prioritize?",
        "When should staffing be strongest?",
        "Are members more valuable than normal customers?",
        "Where is customer experience weakest?",
        "Which payment method dominates?",
    ],
)
st.info(build_question_answer(question, selection))

overview_tab, product_tab, customer_tab, operations_tab, data_tab = st.tabs(
    ["Executive View", "Products", "Customers", "Operations", "Data"]
)

with overview_tab:
    by_city = selection.groupby("City", as_index=False).agg(
        Revenue=("Total", "sum"),
        Gross_income=("gross_income", "sum"),
        Rating=("Rating", "mean"),
        Transactions=("Invoice_ID", "count"),
    )
    daily_sales = selection.groupby("Date", as_index=False)["Total"].sum()

    left, right = st.columns([1.25, 1])
    with left:
        fig = px.line(
            daily_sales,
            x="Date",
            y="Total",
            markers=True,
            title="Revenue Trend",
            labels={"Total": "Revenue"},
            template="plotly_white",
        )
        fig.update_traces(line_color="#2563eb")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(
            by_city.sort_values("Revenue", ascending=False),
            x="City",
            y="Revenue",
            color="Gross_income",
            title="Revenue and Gross Income by City",
            color_continuous_scale=["#93c5fd", "#16a34a"],
            template="plotly_white",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        by_city.sort_values("Revenue", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(format="$%.0f"),
            "Gross_income": st.column_config.NumberColumn(format="$%.0f"),
            "Rating": st.column_config.NumberColumn(format="%.1f"),
        },
    )

with product_tab:
    product_summary = (
        selection.groupby("Product_line", as_index=False)
        .agg(
            Revenue=("Total", "sum"),
            Gross_income=("gross_income", "sum"),
            Quantity=("Quantity", "sum"),
            Avg_rating=("Rating", "mean"),
            Avg_basket=("Total", "mean"),
        )
        .sort_values("Revenue", ascending=False)
    )

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            product_summary,
            x="Revenue",
            y="Product_line",
            orientation="h",
            color="Avg_rating",
            title="Product Line Revenue Ranked",
            color_continuous_scale=["#f97316", "#22c55e"],
            template="plotly_white",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.scatter(
            product_summary,
            x="Quantity",
            y="Gross_income",
            size="Revenue",
            color="Product_line",
            title="Volume vs Profitability",
            labels={"Quantity": "Units sold", "Gross_income": "Gross income"},
            template="plotly_white",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        product_summary,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(format="$%.0f"),
            "Gross_income": st.column_config.NumberColumn(format="$%.0f"),
            "Avg_rating": st.column_config.NumberColumn(format="%.1f"),
            "Avg_basket": st.column_config.NumberColumn(format="$%.0f"),
        },
    )

with customer_tab:
    customer_summary = selection.groupby(["Customer_type", "Gender"], as_index=False).agg(
        Revenue=("Total", "sum"),
        Transactions=("Invoice_ID", "count"),
        Avg_basket=("Total", "mean"),
        Rating=("Rating", "mean"),
    )

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            customer_summary,
            x="Customer_type",
            y="Revenue",
            color="Gender",
            barmode="group",
            title="Revenue by Customer Segment",
            template="plotly_white",
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.box(
            selection,
            x="Customer_type",
            y="Total",
            color="Gender",
            title="Basket Size Distribution",
            labels={"Total": "Basket value"},
            template="plotly_white",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        customer_summary.sort_values("Revenue", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(format="$%.0f"),
            "Avg_basket": st.column_config.NumberColumn(format="$%.0f"),
            "Rating": st.column_config.NumberColumn(format="%.1f"),
        },
    )

with operations_tab:
    hour_summary = selection.groupby("Hour", as_index=False).agg(
        Revenue=("Total", "sum"),
        Transactions=("Invoice_ID", "count"),
        Rating=("Rating", "mean"),
    )
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_summary = selection.groupby("Day", as_index=False)["Total"].sum()
    day_summary["Day"] = pd.Categorical(day_summary["Day"], categories=day_order, ordered=True)
    day_summary = day_summary.sort_values("Day")

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            hour_summary,
            x="Hour",
            y="Revenue",
            title="Revenue by Hour",
            template="plotly_white",
        )
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(
            day_summary,
            x="Day",
            y="Total",
            title="Revenue by Day of Week",
            labels={"Total": "Revenue"},
            template="plotly_white",
        )
        st.plotly_chart(fig, use_container_width=True)

    payment_summary = selection.groupby("Payment", as_index=False)["Total"].sum().sort_values("Total", ascending=False)
    fig = px.pie(
        payment_summary,
        values="Total",
        names="Payment",
        title="Payment Mix",
        hole=0.45,
        template="plotly_white",
    )
    st.plotly_chart(fig, use_container_width=True)

with data_tab:
    st.download_button(
        "Download filtered data",
        data=selection.to_csv(index=False).encode("utf-8"),
        file_name="filtered_supermarket_sales.csv",
        mime="text/csv",
    )
    st.dataframe(selection.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)

st.markdown(
    """
    <style>
    #MainMenu, footer, header {visibility: hidden;}
    div[data-testid="stMetric"] {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 12px 14px;
        background: #ffffff;
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"],
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        color: #0f172a;
    }
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] svg {
        fill: #0f172a;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
