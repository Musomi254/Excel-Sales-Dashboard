# Supermarket Business Dashboard

An interactive Streamlit dashboard for exploring supermarket sales data from an Excel workbook. The goal of this project is to turn raw transactional data into business-friendly insights about revenue, product performance, customer behavior, store operations, and customer experience.

## Project Overview

This dashboard uses `supermarkt_sales.xlsx` as the data source and presents the sales data through interactive filters, KPI cards, charts, tables, and guided business questions.

Instead of only showing static charts, the dashboard is designed to help answer practical questions such as:

- Where are we making the most money?
- Which product lines should we prioritize?
- When should staffing be strongest?
- Are members more valuable than normal customers?
- Where is customer experience weakest?
- Which payment method dominates?

## Features

- Interactive filters for date range, city, product line, customer type, gender, and payment method
- KPI cards for revenue, gross income, transactions, average basket size, units sold, and average rating
- Guided business question selector with plain-English answers
- Executive view with revenue trends and city performance
- Product analysis with revenue ranking and volume-vs-profitability comparison
- Customer analysis by customer type and gender
- Operations view by hour, day of week, and payment mix
- Filtered data table with CSV download

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly
- OpenPyXL
- Excel workbook data source

## Project Structure

```text
Excel_interactive/
├── app.py
├── README.md
├── requirements.txt
├── summary.md
└── supermarkt_sales.xlsx
```

## Getting Started

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Install the required packages:

```powershell
python -m pip install -r requirements.txt
```

Run the dashboard:

```powershell
streamlit run app.py
```

The app expects `supermarkt_sales.xlsx` to remain in the project root.

## Data Notes

The workbook contains supermarket transaction data, including invoice ID, branch, city, customer type, gender, product line, unit price, quantity, tax, total sales, date, time, payment method, cost of goods sold, gross margin percentage, gross income, and rating.

The app derives additional fields such as:

- Transaction hour
- Day of week
- Month
- Revenue per item

These derived fields make it easier to analyze sales patterns over time and compare operational performance.

## Future Improvements

Planned improvements include:

- Add time-series forecasting for revenue, product demand, and customer traffic
- Compare actual sales against forecasted sales
- Add weekly and monthly trend analysis
- Detect unusual sales spikes or drops
- Add forecasting controls for city, product line, and customer segment
- Export forecast results for planning and reporting

## Author

Built as a learning project to practice interactive dashboards, business analytics, and Python-based data storytelling.
