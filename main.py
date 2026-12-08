### This is for the group work, collaborative part of your final project
### This is just a template, feel free to modify the layout, and look and feel as needed
import dash
from dash import html, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px

### Your modules
import analysis.data_modelling as dm  # loading in your data_modeling.py

# load in the dataset
# in our example, we use the Netflix dataset
df = pd.read_csv("data/sample.csv")

# First start by cleaning and preparing the data
# Notice that all data analysis and cleaning is done by using functions defined in data_modelling.py
dm.clean_data(df)

# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.layout = dbc.Container(
    [
        # Dashboard Title
        html.H1("The title of your Dashboard", className="text-center my-4"),
        html.Div(
            dash_table.DataTable(
                data=df.to_dict("records"),
                columns=[{"name": col, "id": col} for col in df.columns],
                style_header={
                    "backgroundColor": "#343a40",
                    "color": "white",
                    "fontWeight": "bold",
                    "textAlign": "left",
                },
                style_data_conditional=[
                    {
                        "if": {"row_index": "odd"},
                        "backgroundColor": "#f2f2f2",
                    }
                ],
                style_cell={
                    "padding": "10px",
                    "textAlign": "left",
                    "border": "1px solid #ddd",
                },
            ),
            style={
                "maxWidth": "1024px",
                "margin": "0 auto",
            },
        ),
    ],
    fluid=True,
)

if __name__ == "__main__":
    app.run(debug=True)
