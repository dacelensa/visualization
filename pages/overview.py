from dash import html, register_page, callback, Input, Output, dcc
from analysis.RQ1 import build_airport_traffic_for_year
import data
import plotly.express as px
import dash_bootstrap_components as dbc
import components as c

register_page(__name__, path="/", name="overview")
layout = html.Div(
    [
        html.Div(
            [
                html.Div(
                    [
                        html.Div([
                            c.filter_component("arrivals-departures-year-filter", "Year", data.year_filter_options, data.year_filter_options[-1]),
                        ]),
                        dbc.Switch(
                            id="hide-top-airport",
                            label="Hide busiest airport/Copenhagen airport",
                            value=False,
                        ),
                    ],
                    className="d-flex flex-row gap-4 align-items-end justify-content-between flex-nowrap border-1",
                ),

                dcc.Graph(id="traffic_annual"),
            ],
            className="flex-fill p-3",
        ),
    ]
)


@callback(
    Output("traffic_annual", "figure"),
    Input("arrivals-departures-year-filter", "value"),
    Input("hide-top-airport", "value"),
)
def update_annual_traffic(year: int, hide_top_airport: bool):
    annual = build_airport_traffic_for_year(
        data.traffic_ds, data.danish_airports, int(year)
    ).reset_index()

    if hide_top_airport:
        totals = annual.groupby("airport_code")["passengers"].sum()
        annual = annual.loc[annual["airport_code"].ne(totals.idxmax())]

    annual["airport"] = annual["airport_code"].map(data.airports["name"])

    return px.bar(
        annual,
        x="passengers",
        y="airport",
        color="direction",
        barmode="group",
        category_orders={"direction": ["Arrivals", "Departures"]},
        labels={
            "airport": "Airport",
            "passengers": "Passengers",
            "direction": "Direction",
        },
        title=f"Arrivals and departures in {year}",
    )
