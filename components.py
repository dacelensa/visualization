import dash
import pandas as pd
from dash import dcc, html
import data as d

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

# def filter_component(id: str, label: str, options: dict|list, value: str) -> html.Div:
#     """
#     Returns an html element with label and dropdown filter.
#     Id = unique identifier for the filter, label = title of the filter, options = avilable options either as a dictionary or as a list, value = default value.
#     """
#     return html.Div(
#         [
#             html.Label(
#                 label,
#                 htmlFor=id,
#                 className="fw-semibold",
#             ),
#             dcc.Dropdown(
#                 id=id,
#                 options=options,
#                 value=value,
#                 clearable=False,
#                 style= {"width": "175px"},
#                 placeholder=label,
#             ),
#         ],
#         className="d-flex flex-column gap-1",
#     )

def filter_component(
        id: str, label: str, options: dict|list, 
        value: str,  #| int | list | None,
        multi: bool = False, ##########
        clearable: bool = False, #############x
        width: str = "175px",
        ) -> html.Div:
    """
    Returns an html element with label and dropdown filter.
    Id = unique identifier for the filter, label = title of the filter, options = avilable options either as a dictionary or as a list, value = default value.
    """
    return html.Div(
        [
            html.Label(
                label,
                htmlFor=id,
                className="fw-semibold",
            ),
            dcc.Dropdown(
                id=id,
                options=options,
                value=value,
                multi= multi, ##########
                clearable=clearable, ########x
                style= {"width": width},
                placeholder=label,
            ),
        ],
        className="d-flex flex-column gap-1",
    )

def filter_panel_component(
    showAirportFilter: bool = True, showYearFilter: bool = True
) -> html.Div:
    """
    Displays panel with all filters.
    """
    
    filters = []

    if showAirportFilter:
        filters.append(filter_component("airport-filter-dropdown", "Airport", d.danish_airports_filter_options, d.danish_airports[0]))

    if showYearFilter:
        filters.append(filter_component("year-filter-dropdown", "Year", d.year_filter_options, d.year_filter_options[-1]))

    return html.Div(
        [
            html.H3("Filters", className="fs-5 fw-bold m-0"),
            html.Div(
                filters,
                className="d-flex flex-row gap-4 align-items-center flex-nowrap",
            ),
        ],
        className="px-3 py-4 d-flex flex-column gap-2",
        style={"backgroundColor": "#CEE7EB"},
    )
