from dash import html, register_page, callback, Input, Output, dcc
import data as d
import components as c
from analysis.RQ2 import build_route_map, calculate_passenger_range, build_most_least_popular_routes
from analysis.RQ3 import build_seasonality_scatter, build_airport_symbols
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")
titleClassName = "fw-bold fs-3 mb-2"
register_page(__name__, path="/routes", name="Routes Map")

EXPLANATION = [
    html.P("Seasonality idx = st.dev/mean of monthly passengers.",className="mb-1"),
    html.P("High index means more passengers are concentrated in a few months.",className="mb-1"),
    html.P("Low index close to zero mean same number of passengers every month.",className="mb-1"),
    ]

popularAirportListStyle = {
    "padding": "0 0 0 16px",
    "margin": "0"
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
                        ], className="d-flex align-items-center justify-content-between"),
                        html.Ol([], id="most-popular-routes-list", style=popularAirportListStyle),
                        html.Hr(),
                        html.Header([
                            html.H4("Least popular routes", style={"fontSize": "20px"}),
                            html.Span("Passengers", style={"fontSize": "14px"})
                        ], className="d-flex align-items-center justify-content-between"),
                        html.Ol([], id="least-popular-routes-list", style=popularAirportListStyle)

                    ],
                    className="border p-3 rounded-3"
                )
            ], className="d-grid align-items-start pt-4 gap-3", style={
                "grid-template-columns": "1fr minmax(250px, 30%)"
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
                       
            html.Div([
                html.Label("Passenger volume",style={"margin-top": "10px", "margin-bottom": "10px"}),
                dcc.RangeSlider(
                    id='passenger-slider',
                    min=0,
                    max=1,
                    step=1,
                    value=[0, 1],
                    tooltip={
                        "placement": "top",
                        "always_visible": True,
                        "style": {"color": "LightSteelBlue", "fontSize": "10px"},
                    }      
                ),        
            ], style = {"width": "600px"}),           
        ]
    ),

    c.section_component(
        "seasonality_scatter_section",
        "Seasonality and distance",
        footer=c.info_box_component("", EXPLANATION),
        content=dcc.Graph(id="seasonality_scatter"),
        ),
    ],
className="flex-fill p-3 d-flex flex-column gap-3"
)


### RQ2

# 1st callback for setting the range slider max value based on passengers
@callback(
    Output("passenger-slider", "max"),
    Output("passenger-slider", "value"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
)

def update_passenger_slider(airport_codes, year):
    pasenger_range = calculate_passenger_range(airport_codes, year, None, "PAS_BRD")
    max_pas= pasenger_range[1]
    slider_value = [0, max_pas]
    return max_pas, slider_value


# 2nd callback - Map
@callback(
    Output("route_map", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
    Input('passenger-slider', 'value')
)
def update_route_map(airport_codes, year, passenger_range):
    return build_route_map(airport_codes, year, None, "PAS_BRD",passenger_range)

# Top and Bottom routes
@callback(
    Output("most-popular-routes-list", "children"),
    Output("least-popular-routes-list", "children"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
    Input('passenger-slider', 'value')
)
def update_route_map(airport_codes, year, passenger_range):
    top_5, bottom_5 = build_most_least_popular_routes(airport_codes, year, None, "PAS_BRD",passenger_range)

    passengerCountClassName = "fs-md fw-bold"
    airportNameClassName = "fs-md"
    listItemClassName = "d-flex align-items-baseline justify-content-between gap-3"

    top_5_routes = []
    for _, row in top_5.iterrows():
        passengers = row["passengers"]
        from_airport_name = d.airports.loc[row["from_code"], "name"]
        to_airport_name = d.airports.loc[row["to_code"], "name"]
        top_5_routes.append(html.Li(html.Div([
            html.Div([
                html.Span(from_airport_name, className=airportNameClassName), " > ", html.Span(to_airport_name, className=airportNameClassName)
            ]),
            html.Span(passengers, className=passengerCountClassName)
        ], className=listItemClassName)))

    bottom_5_routes = []
    for _, row in bottom_5.iterrows():
        passengers = row["passengers"]
        from_airport_name = d.airports.loc[row["from_code"], "name"]
        to_airport_name = d.airports.loc[row["to_code"], "name"]
        bottom_5_routes.append(html.Li(html.Div([
            html.Div([
                html.Span(from_airport_name, className=airportNameClassName), " > ", html.Span(to_airport_name, className=airportNameClassName)
            ]),
            html.Span(passengers, className=passengerCountClassName)
        ], className=listItemClassName)))

    return top_5_routes, bottom_5_routes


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
