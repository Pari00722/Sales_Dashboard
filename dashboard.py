import pandas as pd
import numpy as np
import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.express as px

np.random.seed(42)
dates = pd.date_range(start='2024-08-05', end='2025-08-05', freq='D')
regions = ['North', 'South', 'East', 'West']
categories = ['Electronics', 'Clothing', 'Furniture', 'Grocery']

data = {
    'Date': np.random.choice(dates, size=1000),
    'Region': np.random.choice(regions, size=1000),
    'Category': np.random.choice(categories, size=1000),
    'Sales': np.round(np.random.uniform(100, 1000, size=1000), 2),
    'Units Sold': np.random.randint(1, 20, size=1000)
}

df = pd.DataFrame(data)
df['Month'] = df['Date'].dt.to_period('M').astype(str)

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Sales Dashboard", style={"textAlign": "center"}),

    html.Div([
        html.Label("Select Region:"),
        dcc.Dropdown(
            options=[{"label": region, "value": region} for region in df["Region"].unique()],
            value="North",
            id="region-dropdown"  
        ),
    ], style={"width": "30%", "display": "inline-block", "marginLeft": "5%"}),

    html.Div([
        html.Label("Select Categories:"),
        dcc.Dropdown(
            options=[{"label": cat, "value": cat} for cat in df["Category"].unique()],
            value="Electronics",
            id="category-dropdown"
        ),
    ], style={"width": "30%", "display": "inline-block", "marginLeft": "5%"}),

    html.Div([
        html.Label("Select Date Range:"),
        dcc.DatePickerRange(
            id="date-picker",
            start_date=df["Date"].min(),
            end_date=df["Date"].max()
        )
    ], style={"width": "30%", "display": "inline-block", "marginLeft": "5%"}),

    dcc.Graph(id="sales-line-chart"),
    dcc.Graph(id="units-bar-chart"),

    html.H2("Category Sales Distribution"),
    dcc.Graph(id="category-pie-chart"),

    html.H2("Filtered Data Table"),

    dash_table.DataTable(
        id="data-table",
        columns=[{"name": i, "id": i} for i in df.columns],
        page_size=10,
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "left"}
    )
])

@app.callback(
    Output("sales-line-chart", "figure"),      
    Output("units-bar-chart", "figure"),         
    Input("region-dropdown", "value"),           
    Input("category-dropdown", "value"),
    Input("date-picker", "start_date"),
    Input("date-picker", "end_date")
)
def update_charts(region, category, start_date, end_date):
    filtered_df = df[
        (df["Region"] == region) &
        (df["Category"] == category) &
        (df["Date"] >= start_date) &
        (df["Date"] <= end_date)
    ]
    sales_by_month = filtered_df.groupby("Month")["Sales"].sum().reset_index()
    units_by_month = filtered_df.groupby("Month")["Units Sold"].sum().reset_index()

    line_fig = px.line(sales_by_month, x="Month", y="Sales", title="Monthly Sales")
    bar_fig = px.bar(units_by_month, x="Month", y="Units Sold", title="Units Sold per Month")  

    return line_fig, bar_fig

@app.callback(
    Output("category-pie-chart", "figure"),    
    Output("data-table", "data"),
    Input("region-dropdown", "value")           
)
def update_pie_table(region):
    filtered = df[df["Region"] == region]
    pie_df = filtered.groupby("Category")["Sales"].sum().reset_index()
    pie_fig = px.pie(pie_df, values="Sales", names="Category", title="Sales by Category")

    return pie_fig, filtered.to_dict("records")

if __name__ == "__main__":
    app.run(debug=True)
