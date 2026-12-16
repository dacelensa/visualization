from dash import html, register_page, callback, Input, Output, dcc
from analysis.RQ3 import build_seasonality_scatter, build_route_line_chart, build_route_heatmap, build_airport_symbols
from analysis import data_modelling as dm
import data
import dash_bootstrap_components as dbc
import components as c
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")

titleClassName = "fw-bold fs-3 mb-2"

register_page(__name__, path="/route-seasonality", name="route_seasonality")

##############
SEASONALITY_EXPLANATION = [
    html.P(
        "Seasonality idx = st.dev/mean of monthly passengers."
        "The higher the index, the more the passengers are concentrated in a few months."
        "0 --> same number of passengers every month. >1 usually -->most traffic sits in less than half of the months. "
        "Months without a report count as 0."
    ),
    html.Ul(
        [
            html.Li([
                html.Strong("One year, all months: "),
                "Show how the nr of passengers fluctuate over the year. A holiday route with 2,000 passengers per month in winter "
                "and 12,000 in summer gets a high index. A business route with about 5,000 passengers every month gets an index close to 0.",
            ]),
            html.Li([
                html.Strong("Several years, winter months only (e.g. 2023-2024, December-February): "),
                "the index is calculated over these 6 winter months only, so summer peaks are ignored. It now shows how much "
                "the winter months differ from each other, including differences between years (growth, a route opening or closing) "
                "A high index can therefore mean an unstable route, not necessarily a seasonal one.",
            ]),
        ]
    ),
]
##############

layout = html.Div(
    [
                # Seasonality vs. distance
                html.Div(
                    [
                        html.H2("Seasonality and distance", className=titleClassName),
                        # Textbox
                        c.info_box_component("How is the seasonality index calculated?", SEASONALITY_EXPLANATION),
                        # Filters for seasonality page
                        html.Div(
                            [
                                c.filter_component("route-origin-filter", "Airport (empty = all)", data.danish_airports_filter_options, None,
                                                   clearable=True),
                                c.filter_component("route-destination-filter", "Destinations (empty = busiest routes)", [], [],
                                                   multi=True, clearable=True, width="350px"),
                                c.filter_component("route-top-n-filter", "Max. routes", [5, 10, 20, 30], 10),
                                c.filter_component("route-start-year-filter", "From year", data.year_filter_options, data.year_filter_options[-2]),
                                c.filter_component("route-end-year-filter", "To year", data.year_filter_options, data.year_filter_options[-1]),
                                c.filter_component("route-month-filter", "Months (empty = all)", data.month_filter_options, [],
                                                   multi=True, clearable=True, width="350px"),
                                # dbc.Switch(
                                #     id="hide-top-airport-seasonality",
                                #     label="Hide busiest airport/Copenhagen airport",
                                #     value=False,
                                # ),
                            ],
                            className="d-flex flex-row gap-4 align-items-end justify-content-start flex-nowrap border-1",
                        ),
                        ### Scatterplot
                        dcc.Graph(id="seasonality_scatter"),
                    ]
                ),
                c.section_component(
                    "route-line-section",
                    "Monthly passengers per route",
                    dcc.Graph(id="route_line_chart"),
                ),
                c.section_component(
                    "route-heatmap-section",
                    "Passengers per route and month",
                    dcc.Graph(id="route_heatmap"),
                    filters=[
                        dbc.Switch(id="route-heatmap-log-scale", label="Logarithmic colour scale", value=False),
                    ],
                ),
            ],
            className="flex-fill p-3 d-flex flex-column gap-3",
        )

def _origin_airports(origin_code: str | None) -> list[str]:
    # No airport selected = all Danish airports (overall data)
    return [origin_code] if origin_code else data.danish_airports

### RQ3 Seasonality page filters
@callback(
    Output("route-destination-filter", "options"),
    Output("route-destination-filter", "value"),
    Input("route-origin-filter", "value"),
)
def update_destination_options(origin_code: str | None):
    # New airport -> new list of destinations, and clear the old selection
    return dm.build_destination_options(data.traffic_ds, data.airports, _origin_airports(origin_code)), []


def _build_route_df(origin, destinations, start_year, end_year, months, top_n):
    start_year, end_year = sorted((int(start_year), int(end_year)))
    return dm.build_route_monthly_ds(
        data.traffic_ds,
        data.routes,
        data.airports,
        _origin_airports(origin),
        destinations=destinations or None,  # empty selection = busiest routes
        start_year=start_year,
        end_year=end_year,
        months=months or None,  # empty selection = all months
        top_n=int(top_n),
    )

### RQ3 seasonality Scatterplot
@callback(
    Output("seasonality_scatter", "figure"),
    Input("route-origin-filter", "value"),
    Input("route-destination-filter", "value"),
    Input("route-start-year-filter", "value"),
    Input("route-end-year-filter", "value"),
    Input("route-month-filter", "value"),
    #Input("hide-top-airport-seasonality", "value"),
)
def update_seasonality_scatter(origin, destinations, start_year, end_year, months, 
                               #hide_top_airport: bool
                               ):
    # If the user picks a start year after the end year, swap them
    start_year, end_year = sorted((int(start_year), int(end_year)))
    return build_seasonality_scatter(
        data.traffic_ds,
        data.routes,
        data.airports,
        _origin_airports(origin),
        start_year=start_year,
        end_year=end_year,
        months=months or None,  # empty selection = all months
        destinations=destinations or None,
        airport_symbols=build_airport_symbols(data.airports, data.danish_airports),
        #, hide_busiest_airport=hide_top_airport
    )

### RQ3 Seasonality Line chart
@callback(
    Output("route_line_chart", "figure"),
    Input("route-origin-filter", "value"),
    Input("route-destination-filter", "value"),
    Input("route-start-year-filter", "value"),
    Input("route-end-year-filter", "value"),
    Input("route-month-filter", "value"),
    Input("route-top-n-filter", "value"),
)
def update_route_line_chart(origin, destinations, start_year, end_year, months, top_n):
    df = _build_route_df(origin, destinations, start_year, end_year, months, top_n)
    airport_symbols = build_airport_symbols(data.airports, data.danish_airports)
    return build_route_line_chart(df, airport_symbols)

### RQ3 Seasonality heatmap
@callback(
    Output("route_heatmap", "figure"),
    Input("route-origin-filter", "value"),
    Input("route-destination-filter", "value"),
    Input("route-start-year-filter", "value"),
    Input("route-end-year-filter", "value"),
    Input("route-month-filter", "value"),
    Input("route-top-n-filter", "value"),
    Input("route-heatmap-log-scale", "value"),
)
def update_route_heatmap(origin, destinations, start_year, end_year, months, top_n, log_scale):
    df = _build_route_df(origin, destinations, start_year, end_year, months, top_n)
    return build_route_heatmap(df, log_scale=log_scale)