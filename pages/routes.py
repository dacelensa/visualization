from dash import html, register_page, callback, Input, Output, dcc
import dash_bootstrap_components as dbc
import data as d
import components as c
import plotly.graph_objects as go # or plotly.express as px
from analysis.RQ2 import build_route_map, MEASURE_LABELS

register_page(__name__, path="/routes", name="Routes")



layout = html.Div([
    c.section_component(
        "route_map_section",
        "Passenger traffic routes",
        content=dcc.Graph(id="route_map"),

        filters=[
            c.filter_component(
                "airport-filter", 
                "Airport", 
                d.danish_airports_filter_options,
                d.danish_airports,
                multi=True
            ),
            c.filter_component(
                "year-filter", 
                "Year", 
                d.year_filter_options,
                d.year_filter_options[-1]
            ),
            c.filter_component(
                "month-filter", 
                "Month", 
                d.month_filter_options,
                "1"
            ),
            c.filter_component(
                "measure-filter", 
                "Measure", 
                MEASURE_LABELS,
                "PAS_BRD"
            ),

        ]
    )
])

@callback(
    Output("route_map", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
    Input("month-filter", "value"),
    Input("measure-filter", "value"),
)

def update_route_map(airport_codes, year, month, measure):
    return build_route_map(airport_codes, year, month, measure)