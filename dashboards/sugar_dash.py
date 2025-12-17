import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load data
df = pd.read_csv("data/sugar_data.csv")

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Sugar Sector Dashboard"),

    dcc.Dropdown(
        options=[{"label": m, "value": m} for m in df["Metric"].unique()],
        value="Area under sugarcane (Ha)",
        id="metric-dropdown"
    ),

    dcc.Graph(id="bar-chart"),

    dcc.Graph(id="line-chart")
])

@app.callback(
    [Output("bar-chart", "figure"),
     Output("line-chart", "figure")],
    Input("metric-dropdown", "value")
)
def update_charts(selected_metric):
    filtered = df[df["Metric"] == selected_metric]

    bar_fig = px.bar(
        filtered,
        x="Entity",
        y="Value",
        color="Year",
        title=f"{selected_metric} by Entity"
    )

    line_fig = px.line(
        filtered,
        x="Year",
        y="Value",
        color="Entity",
        title=f"{selected_metric} Trend Over Time"
    )

    return bar_fig, line_fig

if __name__ == "__main__":
    app.run_server(debug=True)
