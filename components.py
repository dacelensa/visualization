import dash
import pandas as pd
from dash import dcc, html, callback, Input, Output, State, dcc
import data as d
import dash_bootstrap_components as dbc
import plotly.express as px
from dash_iconify import DashIconify

def header_component() -> html.Div:
    return dash.html.Header(
        [
            html.H1("Denmark's Air Traffic Exploration", className="fs-3 fw-bold m-0"),
            menu_component(),
        ],
        className="d-flex align-items-center justify-content-between gap-3 px-3",
        style={
            "backgroundColor": 'white',
            "height": "84px",
        },
    )

def menu_component() -> html.Div:
    link_className = "btn"
    link_style = {
        "backgroundColor": px.colors.qualitative.Safe[1],
        "color": "white",
    }
    links = [
        ("Traffic overview", "/"),
        ("Route overview", "/route-overview"),
        ("Destination exploration", "/destination-exploration")
    ]
    return dash.html.Nav(
        [
            dash.dcc.Link(name, href=href, className=link_className, style=link_style)
            for name, href in links
        ],
        className="d-flex gap-3",
    )

def section_component(
    id:str, title:str, content, filters=None, footer=None, filtersEnd=None
):
    section_content = []

    if filters is not None or filtersEnd is not None:
        section_content.append(
            html.Div(
                [
                    html.Div(filters, className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap border-1") if filters is not None else html.Div(),
                    html.Div(filtersEnd, className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap border-1") if filtersEnd is not None else html.Div()
                ],
                className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap bg-light p-3 pt-2 rounded-3"
            )
        )

    section_content.append(
        html.Div(content),
    )

    if footer is not None:
        section_content.append(
            html.Footer(footer)
        )
    

    return html.Section(
        [
            html.Header(
                html.H2(title, className="fw-bold fs-4 mb-3")
            ),
            html.Div(section_content, className="card py-4 px-4 border-1 rounded-4"),
        ],
        id=id,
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
    filters: list,
    additionalFilters: list | None,
    footer
) -> html.Div:
    if filters is None and additionalFilters is None:
        return html.Div()

    filtersRowClassName = "d-flex flex-row gap-3 align-items-center flex-nowrap"
    
    return html.Div(
        [
            html.H3("Filters", className="fs-5 fw-bold m-0"),
            html.Div(
                [
                    html.Div(filters, className=filtersRowClassName) if filters is not None else html.Div(),
                    html.Div(
                        [
                            dbc.Button(
                                [
                                    "Show additional filters ",
                                    DashIconify(icon="mdi:plus", width=16)
                                ],
                                id="filter-toggle",
                                color="secondary",
                                outline=True,
                                n_clicks=0,
                                className="mb-2",
                                style={"display": "none"} if not additionalFilters else {},
                            ),
                            dbc.Collapse(
                                html.Div(additionalFilters, className=filtersRowClassName),
                                id="filter-collapse",
                                is_open=False
                            )
                        ],
                        className="mt-2"
                    ) if additionalFilters is not None else html.Div(),
                    html.Div(footer, className="mt-3") if footer is not None else html.Div()
                ],
            ),
        ],
        className="px-3 py-4 d-flex flex-column gap-2 px-3 pt-3 pb-3 rounded-3 border",
        style={"backgroundColor": "#ffffff"},
    )

@callback(
    Output("filter-collapse", "is_open"),
    Input("filter-toggle", "n_clicks"),
    State("filter-collapse", "is_open"),
    prevent_initial_call=True
)
def toggle_filters(n, is_open):
    return not is_open

def info_box_component(title: str, content: list) -> html.Div:
    """
    Returns a light box with a title and any dash components / text as content.
    """
    return html.Div(
        [html.H3(title, className="fs-5 fw-bold mb-2"), *content],
        className="border rounded p-3 bg-light",
    )