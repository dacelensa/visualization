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
                "Route seasonality", href="/route-seasonality", className=link_className
            ),
            dash.dcc.Link(
                "Routes", href="/routes", className=link_className
            ),
        ],
        className="d-flex gap-3",
    )

def section_component(
    id:str, title:str, content, filters=None, footer=None, filtersEnd=None
):
    section_content = [
        html.H2(title, className="fw-bold fs-4 mb-2")
    ]

    if filters is not None or filtersEnd is not None:
        section_content.append(
            html.Div(
                [
                    html.Div(filters, className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap border-1") if filters is not None else html.Div(),
                    html.Div(filtersEnd, className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap border-1") if filtersEnd is not None else html.Div()
                ],
                className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap"
            )
        )

        # return origin_code if origin_code is not None else data.danish_airports

    section_content.append(
        html.Div(content),
    )

    if footer is not None:
        section_content.append(
            html.Footer(footer)
        )
    
    return html.Section(
        section_content,
        id=id,
        className="card py-3 px-4 border-1",
    )

def filter_component(
        id: str,
        label: str,
        options: dict | list, 
        value: str | int | list | None,
        multi: bool = False,
        clearable: bool = False,
        width: str = "175px",
    ) -> html.Div:
    """
    Returns an html element with label and dropdown filter.
    Id = unique identifier for the filter
    Label = title of the filter
    Options = available options either as a dictionary or as a list
    Value = default value
    Multi = enables multiple values selected
    Clearable = enables user to clear the value
    Width = filter width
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
                multi=multi,
                clearable=clearable,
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

def info_box_component(title: str, content: list) -> html.Div:
    """
    Returns a light box with a title and any dash components / text as content.
    """
    return html.Div(
        [html.H3(title, className="fs-5 fw-bold mb-2"), *content],
        className="border rounded p-3 bg-light",
    )