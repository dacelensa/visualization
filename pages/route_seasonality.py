from dash import html, register_page, callback, Input, Output, dcc
from analysis.RQ3 import build_seasonality_scatter
import data
# import plotly.express as px
import dash_bootstrap_components as dbc
import components as c
# import pandas as pd
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")

titleClassName = "fw-bold fs-3 mb-2"

register_page(__name__, path="/route-seasonality", name="route_seasonality")
layout = html.Div(
    [
                # Seasonality vs. distance
                html.Div(
                    [
                        html.H2("Seasonality and distance", className=titleClassName),
                        html.Div(
                            [
                                c.filter_component("seasonality-start-year-filter", "From year", data.year_filter_options, data.year_filter_options[-1]),
                                c.filter_component("seasonality-end-year-filter", "To year", data.year_filter_options, data.year_filter_options[-1]),
                                c.filter_component("seasonality-month-filter", "Months (empty = all)", data.month_filter_options, [],
                                    multi=True,
                                    clearable=True,
                                    width="350px",
                                ),
                                dbc.Switch(
                                    id="hide-top-airport-seasonality",
                                    label="Hide busiest airport/Copenhagen airport",
                                    value=False,
                                ),
                            ],
                            className="d-flex flex-row gap-4 align-items-end justify-content-start flex-nowrap border-1",
                        ),
                        dcc.Graph(id="seasonality_scatter"),
                    ]
                ),
            ],
            className="flex-fill p-3 d-flex flex-column gap-3",
        )

### RQ3 seasonality & 
@callback(
    Output("seasonality_scatter", "figure"),
    Input("seasonality-start-year-filter", "value"),
    Input("seasonality-end-year-filter", "value"),
    Input("seasonality-month-filter", "value"),
    Input("hide-top-airport-seasonality", "value"),
)
def update_seasonality_scatter(start_year: int, end_year: int, months: list[int] | None, hide_top_airport: bool):
    # If the user picks a start year after the end year, swap them
    start_year, end_year = sorted((int(start_year), int(end_year)))

    # def update_annual_traffic(year: int, hide_top_airport: bool):
    # annual = build_airport_traffic_for_year(
    #     int(year)
    # ).reset_index()

    # if hide_top_airport:
    #     totals = annual.groupby("airport_code")["passengers"].sum()
    #     annual = annual.loc[annual["airport_code"].ne(totals.idxmax())]

    # annual["airport"] = annual["airport_code"].map(data.airports["name"])

    return build_seasonality_scatter(
        data.traffic_ds,
        data.routes,
        data.airports,
        data.danish_airports,
        start_year=start_year,
        end_year=end_year,
        months=months or None,  # empty selection = all months
        hide_busiest_airport=hide_top_airport
    )