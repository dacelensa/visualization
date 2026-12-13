import dash
import pandas as pd
from dash import dcc, html


def header_component() -> html.Div:
    return dash.html.Header(
        [
            html.H1("Denmark's Air Traffic Exploration", className="fs-3 fw-bold m-0"),
            menu_component(),
        ],
        className="d-flex align-items-center justify-content-between gap-3 px-3",
        style={
            "backgroundColor": "#F7F7F7",
            "height": "84px",
        },
    )


def menu_component() -> html.Div:
    link_className = "btn btn-outline-primary"
    return dash.html.Nav(
        [
            dash.dcc.Link("Overview", href="/", className=link_className),
            dash.dcc.Link(
                "Route exploration", href="/route-explore", className=link_className
            ),
        ],
        className="d-flex gap-3",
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

    label_className = "fw-semibold"
    input_style = {"width": "175px"}
    filter_className = "d-flex flex-column gap-1"

    return html.Div(
        [
            html.H3("Filters", className="fs-5 fw-bold m-0"),
            html.Div(
                [
                    html.Div(
                        [
                            html.Label(
                                "Airport",
                                htmlFor="airport-dropdown",
                                className=label_className,
                            ),
                            dcc.Dropdown(
                                id="airport-dropdown",
                                options=airport_options,
                                value=danish_airports[0],
                                clearable=False,
                                style=input_style,
                                placeholder="Select an airport",
                            ),
                        ],
                        className=filter_className,
                    ),
                    html.Div(
                        [
                            html.Label(
                                "Year",
                                htmlFor="year-dropdown",
                                className=label_className,
                            ),
                            dcc.Dropdown(
                                id="year-dropdown",
                                options=year_options,
                                value=year_options[-1],
                                clearable=False,
                                style=input_style,
                                placeholder="Select year",
                            ),
                        ],
                        className=filter_className,
                    ),
                ],
                className="d-flex flex-row gap-4 align-items-center flex-nowrap",
            ),
        ],
        className="px-3 py-4 d-flex flex-column gap-2",
        style={"backgroundColor": "#CEE7EB"},
    )
