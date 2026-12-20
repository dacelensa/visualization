from dash import html, register_page, callback, Input, Output, dcc
import data as d
import components as c
from analysis.RQ2 import build_route_map, build_most_least_popular_routes
from analysis.RQ3 import build_seasonality_scatter, build_airport_symbols
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")

register_page(__name__, path="/route-overview", name="Route overview")

popularAirportListStyle = {
    "padding": "0",
    "margin": "0",
    "listStyleType": "none"
}

layout = html.Div([
    c.section_component(
        "route_map_section",
        "Passenger traffic routes",
        content=[
            html.Div([
                dcc.Graph(id="route_map"),
                html.Div(
                    [
                        html.Header([
                            html.H4("Most popular routes", style={"fontSize": "20px"}),
                            html.Span("Passengers", style={"fontSize": "14px"})
                        ], className="d-flex align-items-center justify-content-between px-3"),
                        html.Ol([], id="most-popular-routes-list", className="px-2", style=popularAirportListStyle),
                        html.Hr(),
                        html.Header([
                            html.H4("Least popular routes", style={"fontSize": "20px"}),
                            html.Span("Passengers", style={"fontSize": "14px"})
                        ], className="d-flex align-items-center justify-content-between px-3"),
                        html.Ol([], id="least-popular-routes-list", className="px-2", style=popularAirportListStyle)

                    ],
                    className="border py-3 rounded-3",
                    style={"marginTop": "48px"}
                )
            ], className="d-grid align-items-start gap-3", style={
                "grid-template-columns": "minmax(0, 1fr) minmax(250px, 30%)"
            })
        ],
        filters=[
            c.filter_component(
                "airport-filter", 
                "Airport", 
                d.danish_airports_filter_options,
                d.danish_airports,
                multi=True,
                clearable=True
            ),
            c.filter_component(
                "year-filter", 
                "Year", 
                d.year_filter_options,
                d.year_filter_options[-1]
            ),          
        ]
    ),

    c.section_component(
        "seasonality_scatter_section",
        "Seasonality and distance",
        content=dcc.Graph(id="seasonality_scatter"),
        ),
    ],
className="flex-fill p-3 d-flex flex-column gap-3"
)


### RQ2
# Callback - Map
@callback(
    Output("route_map", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value")
)
def update_route_map(airport_codes, year):
    return build_route_map(airport_codes, year)

# Top and Bottom routes
@callback(
    Output("most-popular-routes-list", "children"),
    Output("least-popular-routes-list", "children"),
    Input("airport-filter", "value"),
    Input("year-filter", "value")
)
def update_popular_routes(airport_codes, year):
    top_routes, bottom_routes = build_most_least_popular_routes(airport_codes, year)

    passengerCountClassName = "fs-md fw-bold"
    airportNameClassName = "fs-md"
    listItemClassName = "d-flex align-items-baseline justify-content-between gap-3 mb-1 px-2 py-1"
    listItemStyle = {
        "backgroundColor": "#f4f4f4",
        "borderRadius": "8px"
    }

    top_10_routes = []
    for i, (_, row) in enumerate(top_routes.iterrows()):
        passengers = row["passengers"]
        from_airport_name = d.airports.loc[row["from_code"], "name"]
        to_airport_name = d.airports.loc[row["to_code"], "name"]
        top_10_routes.append(html.Li(html.Div([
            html.Div([
                html.Span(f"{i + 1}. "), html.Span(from_airport_name, className=airportNameClassName), " > ", html.Span(to_airport_name, className=airportNameClassName)
            ]),
            html.Span(passengers, className=passengerCountClassName)
        ], className=listItemClassName), style=listItemStyle if i % 2 != 0 else None))

    bottom_10_routes = []
    for i, (_, row) in enumerate(bottom_routes.iterrows()):
        passengers = row["passengers"]
        from_airport_name = d.airports.loc[row["from_code"], "name"]
        to_airport_name = d.airports.loc[row["to_code"], "name"]
        bottom_10_routes.append(html.Li(html.Div([
            html.Div([
                html.Span(f"{i + 1}. "), html.Span(from_airport_name, className=airportNameClassName), " > ", html.Span(to_airport_name, className=airportNameClassName)
            ]),
            html.Span(passengers, className=passengerCountClassName)
        ], className=listItemClassName), style=listItemStyle if i % 2 != 0 else None))

    return top_10_routes, bottom_10_routes


### RQ3 seasonality Scatterplot
@callback(
    Output("seasonality_scatter", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
)
def update_seasonality_scatter(airport_codes, year):

    # Empty airport selection = all Danish airports
    if not airport_codes:
        airport_codes = d.danish_airports

    return build_seasonality_scatter(
        d.traffic_ds,
        d.routes,
        d.airports,
        airport_codes,
        start_year=int(year),
        end_year=int(year),
        months=None,
        destinations=None,
        airport_symbols=build_airport_symbols(
            d.airports,
            d.danish_airports
        ),
    )
