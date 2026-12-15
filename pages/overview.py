from dash import html, register_page, callback, Input, Output, dcc
from analysis.RQ1 import build_airport_traffic_for_year, build_airport_growth_per_year
from analysis.RQ3 import build_seasonality_scatter
import data
import plotly.express as px
import dash_bootstrap_components as dbc
import components as c
import pandas as pd
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")

titleClassName = "fw-bold fs-3 mb-2"

register_page(__name__, path="/", name="overview")
layout = html.Div(
    [
        html.Div(
            [
                # Annual traffic
                c.section_component(
                    "annual_passenger_traffic_section",
                    "Annual passenger traffic", 
                    content=dcc.Graph(id="traffic_annual"),
                    filters=[
                        c.filter_component("arrivals-departures-year-filter", "Year", data.year_filter_options, data.year_filter_options[-1]),
                        dbc.Switch(
                            id="hide-top-airport",
                            label="Hide busiest airport/Copenhagen airport",
                            value=False,
                        ),
                    ]
                ),
                # Traffic growth
                c.section_component(
                    "traffic_growth_section",
                    "Traffic growth", 
                    content=html.Div(id="traffic_growth_graphs", style={
                        "display": "grid",
                        "gap": "16px",
                        "grid-template-columns": "repeat(auto-fit, minmax(min(700px, 100%), 1fr))"
                    }),
                    filters=[
                        c.filter_component("traffic-growth-airport-filter", "Airport", data.danish_airports_filter_options, ['EKBI', 'EKYT', 'EKAH', 'EKCH'], multi=True),
                    ]
                ),
                # Seasonality vs. distance
                html.Div(
                    [
                        html.H2("Seasonality and distance", className=titleClassName),
                        html.Div(
                            [
                                c.filter_component("seasonality-start-year-filter", "From year", data.year_filter_options, data.year_filter_options[-1]),
                                c.filter_component("seasonality-end-year-filter", "To year", data.year_filter_options, data.year_filter_options[-1]),
                                c.filter_component("seasonality-month-filter", "Months (empty = all)", data.month_filter_options, [],
                                    multi=True,
                                    clearable=True,
                                    width="350px",
                                ),
                                dbc.Switch(
                                    id="hide-top-airport-seasonality",
                                    label="Hide busiest airport/Copenhagen airport",
                                    value=False,
                                ),
                            ],
                            className="d-flex flex-row gap-4 align-items-end justify-content-start flex-nowrap border-1",
                        ),
                        dcc.Graph(id="seasonality_scatter"),
                    ]
                ),
            ],
            className="flex-fill p-3 d-flex flex-column gap-3",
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
        int(year)
    ).reset_index()

    if hide_top_airport:
        totals = annual.groupby("airport_code")["passengers"].sum()
        annual = annual.loc[annual["airport_code"].ne(totals.idxmax())]

    annual["airport"] = annual["airport_code"].map(data.airports["name"])

    # Identify airports with no traffic
    no_data_airports = (
        annual.groupby("airport")["passengers"]
        .sum()
    )
    no_data_airports = no_data_airports[no_data_airports == 0].index

    # Hide individual labels
    annual["label"] = annual["passengers"].apply(
        lambda x: "" if x == 0 else f"{x:,.0f}"
    )

    fig = px.bar(
        annual,
        x="passengers",
        y="airport",
        color="direction",
        barmode="group",
        category_orders={"direction": ["Arrivals", "Departures"]},
        color_discrete_map={
            "Arrivals": "#3775E7",
            "Departures": "#F07A35"
        },
        labels={
            "airport": "Airport",
            "passengers": "Passengers",
            "direction": "Direction",
        },
        text = "label",
        title=f"Arrivals and departures in {year}",
        template="zephyr"
    )
    fig.update_traces(
        textposition="outside",
        textfont=dict(
            size=13,
            color="#344054"
        ),
        cliponaxis=False,
        marker_line_width=0
    )
     # Add one "No data" label per airport
    for airport in no_data_airports:
        fig.add_annotation(
            x=0,
            y=airport,
            text="No data",
            showarrow=False,
            xanchor="left",
            xshift=5,
            font=dict(
                size=12,
                color="#98A2B3"
            )
        )
        
    return fig


@callback(
    Output("traffic_growth_graphs", "children"),
    Input("traffic-growth-airport-filter", "value")
)
def update_traffic_growth(airport_codes: list[str]):
    print(airport_codes)
    if not airport_codes:
        return []
    
    graphs = []
    dfs = {}

    offset = 5
    baselineYear = data.year_filter_options[0]
    baselineValue = 100

    y_min = 100000
    y_max = -100000

    for airport_code in airport_codes:
        df = build_airport_growth_per_year(airport_code)
        dfs[airport_code] = df

        min = df["index"].min() - offset
        if min < y_min:
            y_min = min
        max = df["index"].max() + offset
        if max > y_max:
            y_max = max

    for airport_code in airport_codes:
        df = dfs[airport_code]
        airport = data.airports.loc[airport_code, "name"]

        df["difference"] = df["index"] - baselineValue

        # Create labels showing the actual index values
        df["label"] = df["index"].round().astype(int).astype(str)

        # Create the color category
        df["direction"] = "Increase"
        df.loc[df["index"] < baselineValue, "direction"] = "Decrease"


        fig = px.bar(
            df,
            x="year",
            y="difference",
            text="label",
            title=airport,
            color="direction",
            labels={"direction": "Growth"},
            color_discrete_map={
                "Decrease": "#E63F3F",
                "Increase": "#00BE26"
            },
            template="zephyr"
        )

        fig.update_traces(
            base=baselineValue,  
            textposition="outside",
            textfont=dict(size=12, color="#344054"),
            cliponaxis=False
        )

        fig.add_hline(
            y=baselineValue,
            line_dash="dash",
            line_color="black"
        )

        fig.add_annotation(
            x=0.01,
            y=0.98,
            xref="paper",
            yref="paper",
            text="Baseline = 100",
            showarrow=False,
            xanchor="left",
            yanchor="top",
            font=dict(size=11, color="#555555"),
            bgcolor="white"
        )

        fig.update_layout(
            yaxis=dict(
                range=[
                y_min, y_max
                ],
                tickmode="linear",
                tick0=baselineValue - offset,
                dtick=5,
                title="Passenger index"
            ),
            xaxis=dict(
                dtick=1,
                title="Year"
            ),
            dragmode="zoom"
        )

        fig.update_xaxes(
            ticklabelstandoff=10
        )

        graph = dcc.Graph(figure=fig)
        graphs.append(graph)

    return graphs

### RQ3 seasonality & 
@callback(
    Output("seasonality_scatter", "figure"),
    Input("seasonality-start-year-filter", "value"),
    Input("seasonality-end-year-filter", "value"),
    Input("seasonality-month-filter", "value"),
    Input("hide-top-airport-seasonality", "value"),
)
def update_seasonality_scatter(start_year: int, end_year: int, months: list[int] | None, hide_top_airport: bool):
    # If the user picks a start year after the end year, swap them
    start_year, end_year = sorted((int(start_year), int(end_year)))

    # def update_annual_traffic(year: int, hide_top_airport: bool):
    # annual = build_airport_traffic_for_year(
    #     int(year)
    # ).reset_index()

    # if hide_top_airport:
    #     totals = annual.groupby("airport_code")["passengers"].sum()
    #     annual = annual.loc[annual["airport_code"].ne(totals.idxmax())]

    # annual["airport"] = annual["airport_code"].map(data.airports["name"])

    return build_seasonality_scatter(
        data.traffic_ds,
        data.routes,
        data.airports,
        data.danish_airports,
        start_year=start_year,
        end_year=end_year,
        months=months or None,  # empty selection = all months
        hide_busiest_airport=hide_top_airport
    )