from dash import html, register_page, callback, Input, Output, State, dcc
from analysis.RQ3 import build_route_heatmap
from analysis import data_modelling as dm
import data
import dash_bootstrap_components as dbc
import components as c
from dash_bootstrap_templates import load_figure_template
from analysis.RQ4 import (build_nearby_destinations, create_destination_scatterplot, create_destination_polar_chart)
import plotly.graph_objects as go
import dash_bootstrap_components as dbc

load_figure_template("zephyr")

titleClassName = "fw-bold fs-3 mb-2"

register_page(__name__, path="/route-seasonality", name="Route seasonality")

##############
EXPLANATION =   [
        html.P("No airport selected = show all.", className="mb-1"),
        html.P("No destination selected = busiest routes.", className="mb-1"),
        html.P("No month selected = show all.", className="mb-1"),
    ]
#############

# Dictionairies for dest. Airports and dest. Countries.
destination_names = data.airports["name"].to_dict()
airport_countries = data.airports["country"].to_dict()

layout = html.Div(
    [
        html.H2("Seasonality and distance", className=titleClassName),

        # Filters
        c.filter_panel_component(
            filters=[
                c.filter_component(
                    "route-origin-filter", "Airport",
                    data.danish_airports_filter_options, ["EKCH", "EKBI"],
                    multi=True, clearable=True
                ),

                c.filter_component(
                    "explore-destination-filter", "Target airport",
                    [], None, clearable=False, width="350px"
                ),

                c.filter_component(
                    "route-start-year-filter", "From year",
                    data.year_filter_options, data.year_filter_options[-2]
                ),

                c.filter_component(
                    "route-end-year-filter", "To year",
                    data.year_filter_options, data.year_filter_options[-1]
                ),
            ],
            additionalFilters=[
                c.filter_component(
                    "route-month-filter", "Months",
                    data.month_filter_options, [],
                    multi=True, clearable=True, width="350px"
                ),

                c.filter_component(
                    "route-destination-filter", "Countries (optional)",
                    [], [], multi=True, clearable=True, width="350px"
                ),

                c.filter_component(
                    "route-top-n-filter", "Max. routes",
                    [5, 10, 20, 30], 10
                ),
                dbc.Switch(
                    id="explore-same-country-filter",
                    label="Same country only",
                    value=False
                ),
            ],
            # Explanation textbox
            footer=c.info_box_component("", EXPLANATION),
        ),

        # RQ4 Scatterplot
        c.section_component(
            "destination-scatter-section",
            "Explore alternative destinations",
            html.Div([
                html.P(
                    "Explore alternative destinations within 500 km from the chosen destination. "
                    "Each point represents one route. Each shape represents a danish airport. "
                    "The higher up, the more passengers the route had within the chosen timespan. "
                    "The further to the right the point is, the further away it is from the chosen destination."
                ),
            dcc.Graph(id="destination_scatterplot"),
        ]),
        ),

        # RQ4 Polar chart
        c.section_component(
            "destination-polar-section",
            "Alternative destinations by departure airport",
            html.Div([
                html.P(
                    "Each circle represents one route. The size is determined by the amount of passengers " 
                    "within the chosen time period. The color depends on the chosen departure. The further away from"
                    " the middle, the further away from the chosen destination."
                ),
            dcc.Graph(id="destination_polar_chart"),
        ]),
        ),

        # RQ3 Heatmap
        c.section_component(
            "route-heatmap-section",
            "Passengers per route and month",
            dcc.Graph(id="route_heatmap"),
        ),
    ],
    className="flex-fill p-3 d-flex flex-column gap-3",
)
def _origin_airports(origin_codes):

    if origin_codes is None or len(origin_codes) == 0:
        return list(data.danish_airports)

    return list(origin_codes)

def _destination_airport_codes(selected_countries: list[str] | None) -> list[str] | None:
    #    Convert selected destination country names into airport codes.
    if not selected_countries:
        return None

    return data.airports.loc[data.airports["country_name"].isin(selected_countries)].index.tolist()

### RQ3 Seasonality page filters
@callback(
    Output("route-destination-filter", "options"),
    Output("route-destination-filter", "value"),
    Input("route-origin-filter", "value"),
)
def update_destination_options(origin_code: str | None):
    # New airport -> new list of destinations, and clear the old selection
    return dm.build_destination_country_filter_options(data.traffic_ds, data.airports, _origin_airports(origin_code)), []


def _build_route_df(origin, destinations, start_year, end_year, months, top_n, destination=None, same_country=False):
    start_year, end_year = sorted((int(start_year), int(end_year)))
    destination_codes = _destination_airport_codes(destinations)
    # if same country is enabled, show airports in the same country.
    # if target airport is selected, show routes to that specific airport.
    # if no target airport selected, use the existing country filter.
    if destination:
        if same_country:
            country = airport_countries.get(destination)

            codes = data.airports.loc[
                data.airports["country"] == country
            ].index.tolist()
        else:
            codes = [destination]

        if destination_codes is None:
            destination_codes = codes
        else:
            destination_codes = [
                code for code in codes
                if code in destination_codes
            ]
    return dm.build_route_monthly_ds(
        data.traffic_ds,
        data.routes,
        data.airports,
        _origin_airports(origin),
        destinations=destination_codes,
        start_year=start_year,
        end_year=end_year,
        months=months or None,
        top_n=int(top_n),
    )

# ### RQ3 seasonality Scatterplot
# @callback(
#     Output("seasonality_scatter", "figure"),
#     Input("route-origin-filter", "value"),
#     Input("route-destination-filter", "value"),
#     Input("route-start-year-filter", "value"),
#     Input("route-end-year-filter", "value"),
#     Input("route-month-filter", "value"),
#     #Input("hide-top-airport-seasonality", "value"),
# )
# def update_seasonality_scatter(origin, destinations, start_year, end_year, months, 
#                                #hide_top_airport: bool
#                                ):
#     # If the user picks a start year after the end year, swap them
#     start_year, end_year = sorted((int(start_year), int(end_year)))
#     return build_seasonality_scatter(
#         data.traffic_ds,
#         data.routes,
#         data.airports,
#         _origin_airports(origin),
#         start_year=start_year,
#         end_year=end_year,
#         months=months or None,  # empty selection = all months
#         destinations=_destination_airport_codes(destinations),
#         airport_symbols=build_airport_symbols(data.airports, data.danish_airports),
#         #, hide_busiest_airport=hide_top_airport
#     )

### RQ3 Seasonality heatmap
@callback(
    Output("route_heatmap", "figure"),
    Input("route-origin-filter", "value"),
    Input("route-destination-filter", "value"),
    Input("route-start-year-filter", "value"),
    Input("route-end-year-filter", "value"),
    Input("route-month-filter", "value"),
    Input("route-top-n-filter", "value"),
    Input("explore-destination-filter", "value"),
    Input("explore-same-country-filter", "value")
    #Input("route-heatmap-log-scale", "value"),
)
def update_route_heatmap(origin, destinations, start_year, end_year, months, top_n, destination, same_country):
    df = _build_route_df(origin, destinations, start_year, end_year, months, top_n, destination, same_country)

    if df.empty:
        return go.Figure()

    return build_route_heatmap(df)

### RQ4 Target airport filter ###
@callback(
    Output("explore-destination-filter", "options"),
    Output("explore-destination-filter", "value"),
    Input("route-origin-filter", "value"),
    Input("route-destination-filter", "value"),
    State("explore-destination-filter", "value"),
)
def update_target_airport_options(origin, countries, current_destination):

    starting_airports = _origin_airports(origin)

    destination_codes = data.routes.loc[
        data.routes["from_code"].isin(starting_airports),
        "to_code"
    ].unique()

    available_airports = data.airports.loc[
        data.airports.index.isin(destination_codes)
    ]

    if countries:
        available_airports = available_airports.loc[
            available_airports["country_name"].isin(countries)
        ]

    options = [
        {"label": destination_names.get(code, code), "value": code}
        for code in available_airports.index
    ]

    values = [option["value"] for option in options]

    if current_destination in values:
        return options, current_destination

    return options, "LFPG" if "LFPG" in values else None

### RQ4 Visualizations
@callback(
    Output("destination_scatterplot", "figure"),
    Output("destination_polar_chart", "figure"),
    Input("route-origin-filter", "value"),
    Input("route-destination-filter", "value"),
    Input("route-start-year-filter", "value"),
    Input("route-end-year-filter", "value"),
    Input("route-month-filter", "value"),
    Input("explore-destination-filter", "value"),
    Input("explore-same-country-filter", "value"),
)
def update_destination_charts(
    origin, countries, start_year, end_year,
    months, destination, same_country
):
    radius = 500

    if destination is None:
        return go.Figure(), go.Figure()

    start_year, end_year = sorted((int(start_year), int(end_year)))

    result = build_nearby_destinations(
        traffic_ds=data.traffic_ds,
        airports=data.airports,
        routes=data.routes,
        starting_airports=_origin_airports(origin),
        destination=destination,
        start_year=start_year,
        end_year=end_year,
        months=months or None,
        radius=radius
    )

    if countries:
        result = result[
            result["to_code"].isin(
                _destination_airport_codes(countries)
            )
        ]

    if same_country:
        selected_country = airport_countries.get(destination)

        result = result[
            result["to_code"].map(airport_countries) == selected_country
        ]

    if result.empty:
        return go.Figure(), go.Figure()

    return (
        create_destination_scatterplot(result),
        create_destination_polar_chart(result, radius)
    )