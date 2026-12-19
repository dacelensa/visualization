from dash import html, register_page, callback, Input, Output, dcc
from analysis.RQ3 import build_route_heatmap
from analysis import data_modelling as dm
import data
import dash_bootstrap_components as dbc
import components as c
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")

titleClassName = "fw-bold fs-3 mb-2"

register_page(__name__, path="/route-seasonality", name="route_seasonality")

##############
EXPLANATION =   [
        html.P("No airport selected = show all.", className="mb-1"),
        html.P("No destination selected = busiest routes.", className="mb-1"),
        html.P("No month selected = show all.", className="mb-1"),
    ]
#############

layout = html.Div(
    [
                # Seasonality vs. distance
                html.Div(
                    [
                        html.H2("Seasonality and distance", className=titleClassName),
                        # Filters for seasonality page
                        html.Div(
                            [
                                c.filter_component("route-origin-filter", "Airport", data.danish_airports_filter_options, None, multi=True,
                                                   clearable=True),
                                c.filter_component("route-destination-filter", "Destinations", [], [],
                                                   multi=True, clearable=True, width="350px"),
                                c.filter_component("route-top-n-filter", "Max. routes", [5, 10, 20, 30], 10),
                                c.filter_component("route-start-year-filter", "From year", data.year_filter_options, data.year_filter_options[-2]),
                                c.filter_component("route-end-year-filter", "To year", data.year_filter_options, data.year_filter_options[-1]),
                                c.filter_component("route-month-filter", "Months", data.month_filter_options, [],
                                                   multi=True, clearable=True, width="350px"),
                            ],
                            className="d-flex flex-row gap-4 align-items-end justify-content-start flex-nowrap border-1",
                        ),
                        # Textbox
                        c.info_box_component("", EXPLANATION),
                        # ### Scatterplot
                        # dcc.Graph(id="seasonality_scatter"),
                    ]
                ),
                c.section_component(
                    "route-heatmap-section",
                    "Passengers per route and month",
                    dcc.Graph(id="route_heatmap"),
                ),
            ],
            className="flex-fill p-3 d-flex flex-column gap-3",
        )

def _origin_airports(origin_code: str | None) -> list[str]:
    # No airport selected = all Danish airports (overall data)
    return [origin_code] if origin_code else data.danish_airports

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


def _build_route_df(origin, destinations, start_year, end_year, months, top_n):
    start_year, end_year = sorted((int(start_year), int(end_year)))
    destination_codes = _destination_airport_codes(destinations)
    return dm.build_route_monthly_ds(
        data.traffic_ds,
        data.routes,
        data.airports,
        _origin_airports(origin),
        destinations=destination_codes,
        start_year=start_year,
        end_year=end_year,
        months=months or None,  # empty selection = all months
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
    #Input("route-heatmap-log-scale", "value"),
)
def update_route_heatmap(origin, destinations, start_year, end_year, months, top_n):
    df = _build_route_df(origin, destinations, start_year, end_year, months, top_n)
    return build_route_heatmap(df)