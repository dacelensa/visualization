### This is for the group work, collaborative part of your final project
### This is just a template, feel free to modify the layout, and look and feel as needed
import dash
from dash import html, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import components

### Your modules
import analysis.data_modelling as dm
import analysis.data_loading as dl

# Import all data
traffic_data = dl.load_airport_traffic_json()

airport_data = dl.load_airports_csv()
airport_data = dm.normalize_airport_data(airport_data)

# Build data structures
airports = dm.build_airports_ds(traffic_data, airport_data)
# Usage: airports.loc["AIRPORT_CODE", "FIELD_NAME" | ["FIELD_NAME_1", "FIELD_NAME_2"]]

danish_airports = dm.build_danish_airports_ds(airports)
# Usage: danish_airports[<index>]

traffic_ds = dm.build_traffic_ds(traffic_data)
print(traffic_ds.head(10))

# Examples
## Select Billund as entry airport
test_airport_code = "EKBI"


def print_total_arrivals_for_airport(airport_code: str):
    data = traffic_ds.xs(airport_code, level="from_code")
    arrivals = data.loc[data["measure"].eq("PAS_BRD_ARR")]
    print(
        arrivals.rename(columns={"to_code": "arrived_from"})
        .assign(arrived_at=airport_code)[
            ["arrived_from", "arrived_at", "period", "passengers"]
        ]
        .reset_index()
        .head()
    )


print_total_arrivals_for_airport(test_airport_code)


app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], use_pages=True)
app.layout = dbc.Container(
    [
        # Dashboard Title
        html.H1("Denmark's Air Traffic Exploration", className="text-center my-4"),
        components.menu_component(),
        components.filter_component(traffic_ds, danish_airports, airports),
        dash.page_container,
    ],
    fluid=True,
)

if __name__ == "__main__":
    app.run(debug=True)
