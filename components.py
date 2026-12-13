import dash
import pandas as pd
from dash import dcc, html


def menu_component() -> html.Div:
    return dash.html.Nav(
        [
            dash.dcc.Link("Overview", href="/"),
            dash.dcc.Link("Route exploration", href="/route-explore"),
        ]
    )


def filter_component(
    traffic_data: pd.DataFrame, danish_airports: list[str], airports: pd.DataFrame
) -> html.Div:
    year_min = 2014
    year_max = 2024
    traffic_years = traffic_data["period"].str[:4].astype(int)
    year_options = sorted(
        traffic_years[traffic_years.between(year_min, year_max)].unique().tolist()
    )
    airport_options = airports.loc[danish_airports, "name"].to_dict()
    return html.Div(
        [
            html.Div(
                [
                    html.Label("Airport", htmlFor="airport-dropdown"),
                    dcc.Dropdown(
                        id="airport-dropdown",
                        options=airport_options,
                        value=danish_airports[0],
                        clearable=False,
                    ),
                ],
                style={"display": "flex", "flex-direction": "column", "gap": "6px"},
            ),
            html.Div(
                [
                    html.Label("Year", htmlFor="year-dropdown"),
                    dcc.Dropdown(
                        id="year-dropdown",
                        options=year_options,
                        value=year_options[-1],
                        clearable=False,
                    ),
                ],
                style={"display": "flex", "flex-direction": "column", "gap": "6px"},
            ),
        ],
        style={
            "display": "flex",
            "flex-direction": "row",
            "flex-wrap": "nowrap",
            "align-items": "center",
            "gap": "12px",
        },
    )
