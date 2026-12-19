import math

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
                html.Div(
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
                ),
                # Traffic growth
                html.Div(
                    c.section_component(
                        "traffic_growth_section",
                        "Traffic growth", 
                        content=html.Div(id="traffic_growth_graphs", style={
                            "display": "grid",
                            "gap": "16px",
                            "padding-top": "16px",
                            "grid-template-columns": "repeat(2, 1fr)"
                        }),
                        filters=[
                            c.filter_component("traffic-growth-airport-filter", "Airport", data.danish_airports_filter_options, ['EKBI', 'EKYT', 'EKAH', 'EKCH'], multi=True),
                        ],
                        filtersEnd=[
                            # TODO: Legend
                        ]
                    )
                )
            ],
            style={"display": "grid", "gap": "16px", "grid-template-columns": "3fr 4fr"},
            className="p-3 gap-3",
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
        color_discrete_sequence=px.colors.qualitative.Safe,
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
        marker_line_width=0,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Direction: %{fullData.name}<br>"
            "Passengers: %{x:,.0f}"
            "<extra></extra>"
            )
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
                weight="bold",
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

    interval = 20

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
            color_discrete_sequence=px.colors.qualitative.Safe,
            template="zephyr"
        )

        fig.update_traces(
            base=baselineValue,  
            textposition="outside",
            textfont=dict(size=13, color="#344054"),
            cliponaxis=False
        )

        fig.add_hline(
            y=baselineValue,
            line_dash="dash",
            line_color="#667781"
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
            font=dict(size=11, color="#555555", weight="bold"),
            bgcolor="white"
        )

        y_axis_min = math.floor(y_min / interval) * interval
        y_axis_max = math.ceil((y_max + 5) / interval) * interval

        fig.add_hline(
            y=y_axis_max,
            line_dash="solid",
            line_color="#EDEDED"
        )
        fig.update_layout(
            yaxis=dict(
                range=[
                    y_axis_min, y_axis_max
                ],
                tickmode="linear",
                tick0=baselineValue,
                dtick=interval,
                title="Passenger index",
                color="#667781",
            ),
            xaxis=dict(
                dtick=1,
                title="Year"
            ),
            dragmode="zoom",
            showlegend=False,
            margin=dict(l=40, r=10, t=45, b=0),
            autosize=True,
            title_pad=dict(t=0, b=0),
            height=300,
            bargap=0.25,
            bargroupgap=0.25
        )

        fig.update_xaxes(
            ticklabelstandoff=10
        )

        graph = dcc.Graph(figure=fig)
        graphs.append(graph)

    return graphs