### This is for the group work, collaborative part of your final project
### This is just a template, feel free to modify the layout, and look and feel as needed
import dash
from dash import html, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import components
import data

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], use_pages=True)
app.layout = dbc.Container(
    [
        # Dashboard Title
        html.H1("Denmark's Air Traffic Exploration", className="text-center my-4"),
        components.menu_component(),
        components.filter_component(
            data.traffic_ds, data.danish_airports, data.airports
        ),
        dash.page_container,
    ],
    fluid=True,
)

if __name__ == "__main__":
    app.run(debug=True)
