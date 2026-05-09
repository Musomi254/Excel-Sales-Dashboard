# Project Summary

## What I Built

In this project, I turned an Excel sales workbook into an interactive business dashboard using Python and Streamlit. The dashboard makes it easier to explore supermarket sales data and answer business questions without manually filtering rows in Excel.

The final dashboard includes filters, KPI cards, charts, summary tables, and a business question section that gives plain-English answers based on the selected data. This helped move the project from a simple visualization exercise into a more useful analytics tool.

## What I Learned

One of the biggest things I learned was how to connect raw data to real business questions. At first, the dashboard was mostly showing charts, but I started thinking more about what a manager or business owner would actually want to know. Questions like "Which products should we prioritize?" or "When should staffing be strongest?" made the dashboard feel more practical.

I also learned more about working with Excel data in Python. The project uses Pandas to load and clean the workbook, including date and time fields. Creating new columns like hour, day of week, month, and revenue per item showed me how small transformations can make the data much more useful.

Another important lesson was dashboard design. A dashboard is not only about showing data; it is about making the data readable and useful. I worked with Streamlit layouts, sidebar filters, tabs, KPI cards, Plotly charts, and custom CSS. I also learned that visual styling matters because colors, contrast, and layout can affect whether the user can actually understand the dashboard.

I learned how interactive filters can change the way a dashboard is used. Instead of looking at one fixed report, the user can explore different cities, customer segments, product lines, payment methods, and date ranges. This makes the dashboard more flexible and closer to a real business intelligence tool.

## Business Insights the Dashboard Supports

The dashboard helps explore:

- Total revenue and gross income
- Average basket size
- Number of transactions
- Product line performance
- City-level revenue differences
- Customer type and gender behavior
- Hourly and daily sales patterns
- Payment method preferences
- Customer rating differences

These insights can support decisions about inventory, staffing, customer targeting, product focus, and store performance.

## Challenges

One challenge was making sure the app worked with the current Python environment. Some older package versions were no longer reliable, so the dependencies had to be updated. This showed me why maintaining `requirements.txt` is important for keeping a project usable over time.

Another challenge was making the dashboard visually clear. Some text became hard to see because of the theme colors, so I had to adjust the styling. This reminded me that testing the actual user interface is just as important as writing the code.

## Future Plan: Time-Series Forecasting

The next major goal for this dashboard is to add time-series forecasting. Right now, the dashboard explains what happened in the past. The future version should also help estimate what may happen next.

The forecasting feature could be used to predict:

- Daily or weekly revenue
- Sales by product line
- Customer traffic by hour or day
- Gross income trends
- Demand for specific cities or customer segments

This would make the dashboard more useful for planning. For example, if the forecast shows that sales usually increase on certain days or during certain hours, the business could plan staffing, inventory, and promotions more intelligently.

## Forecasting Roadmap

The future forecasting work could follow these steps:

1. Prepare the data for time-series analysis by grouping sales by date, week, month, city, and product line.
2. Add trend views that show historical daily, weekly, and monthly performance.
3. Build a baseline forecasting model using moving averages or simple exponential smoothing.
4. Compare baseline models with more advanced models such as Prophet, ARIMA, or machine learning regressors.
5. Add forecast charts directly into the Streamlit dashboard.
6. Allow users to filter forecasts by city, product line, or customer segment.
7. Add forecast accuracy metrics such as MAE, RMSE, and MAPE.
8. Export forecast results for reporting and business planning.

## Final Reflection

This project helped me understand how data analytics, dashboard design, and business thinking fit together. I learned that a useful dashboard is not just a collection of charts. It should help people ask better questions, understand performance quickly, and make more informed decisions.

The next step is to move from descriptive analytics to predictive analytics. Adding time-series forecasting will make the dashboard stronger because it will not only explain past sales, but also support future planning.
