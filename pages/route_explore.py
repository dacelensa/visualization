from dash import html, register_page, callback, Input, Output, State, dcc
from analysis.RQ4 import build_nearby_destinations
from analysis import data_modelling as dm
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import data
import components as c
from dash_bootstrap_templates import load_figure_template
import dash_bootstrap_components as dbc

load_figure_template("zephyr")
titleClassName = "fw-bold fs-3 mb-2"
analogous_palette = [
    "#34456B",
    "#4C78A8",
    "#5DA5A3",
    "#72B7B2",
    "#8CD17D",
    "#B7E075",
    "#E0C775"
]

iata_codes = {
    "EKCH": "CPH",
    "EKBI": "BLL",
    "EKAH": "AAR",
    "EKYT": "AAL",
    "EKEB": "EBJ",
    "EKKA": "KRP",
    "EKRN": "RNN",
    "EKSB": "SGD"
}

# Destination filter names
destination_names = data.airports["name"].to_dict()

# List of the Countries for filtering
country_options = sorted(
    data.airports["country"].dropna().unique().tolist()
)
# Creating a dictionairy with the airports and its corresponding country
airport_countries = data.airports["country"].to_dict()

register_page(__name__, path="/route-explore", name="route_explore")

def create_destination_scatterplot(result):

    plot_data = result.copy()

    plot_data["plot_color"] = plot_data["display_name"]

    plot_data.loc[
        plot_data["destination_type"] == "Selected",
        "plot_color"
    ] = "Selected"

    plot_data["departure_code"] = plot_data["from_code"].map(
        iata_codes
    )

    fig = px.scatter(
        plot_data,
        x="distance_from_destination",
        y="passengers",
        color="plot_color",
        symbol="departure_code",
        hover_name="display_name",
        text="display_name",
        color_discrete_map={
            "Selected": "#664972"
        },
        color_discrete_sequence=px.colors.qualitative.Safe,
        labels={
            "distance_from_destination": "Distance from selected destination (km)",
            "passengers": "Number of passengers",
            "departure_code": "Departure airport",
            "destination_type": "Destination type"
        },
        title="Explore alternative destinations",
        template="zephyr"
    )

    fig.update_traces(
        marker=dict(size=13, opacity=0.8),
        textposition="top center"
    )

    fig.update_layout(height=550)
    fig.update_layout(showlegend=False)

    return fig

def create_destination_polar_chart(result, radius):
    polar_data = result.copy()
    polar_data["departure_code"] = polar_data["from_code"].map(
            iata_codes
        )
    departures = polar_data["departure_code"].unique()
    sector_width = 360 / len(departures)
    #new col for angles
    polar_data["angle"] = 0.0
    #loop through the airports
    for i, airport in enumerate(departures):

        mask = polar_data["departure_code"] == airport

        # Calculate the start and end of the sector
        start_angle = i * sector_width
        end_angle = start_angle + sector_width

        # Count the number of routes
        number_of_routes = mask.sum()

        # Generate evenly spaced angles
        angles = np.linspace(
            start_angle,
            end_angle,
            number_of_routes + 2
        )

        # Remove the sector boundaries
        angles = angles[1:-1]
        polar_data.loc[mask, "angle"] = angles

    print(polar_data[["departure_code", "display_name", "angle"]])

    sector_fig = px.scatter_polar(
        polar_data,
        r="distance_from_destination",
        theta="angle",
        size="passengers",
        color="departure_code",
        hover_name="display_name",
        size_max=35
    )

    sector_fig.update_polars(
    radialaxis_range=[0, radius],
    radialaxis_dtick=100,
    radialaxis_ticksuffix=" km",

    angularaxis_tickmode="array",
    angularaxis_tickvals=[
        (i + 0.5) * sector_width
        for i in range(len(departures))
    ],
    angularaxis_ticktext=list(departures),
    angularaxis_showgrid=False
)

    sector_fig.update_layout(height=550)

    return sector_fig

layout = html.Div(
    [
        html.Div(
            [
                html.H2(
                    "Route exploration",
                    className=titleClassName
                ),

                # Filters
                html.Div(
                    [
                        c.filter_component(
                            "explore-origin-filter",
                            "Departure airports",
                            data.danish_airports_filter_options,
                            ["EKCH", "EKBI"],
                            multi=True,
                            clearable=True,
                            width="300px"
                        ),

                        c.filter_component(
                            "explore-country-filter",
                            "Country (empty = all)",
                            country_options,
                            None,
                            clearable=True,
                            width="180px"
                        ),

                        c.filter_component(
                            "explore-destination-filter",
                            "Destination",
                            [],
                            None,
                            clearable=False,
                            width="350px"
                        ),

                        c.filter_component(
                            "explore-year-filter",
                            "Year",
                            data.year_filter_options,
                            data.year_filter_options[-1]
                        ),

                        c.filter_component(
                            "explore-month-filter",
                            "Month",
                            data.month_filter_options,
                            7
                        ),

                        dbc.Switch(
                            id="explore-same-country-filter",
                            label="Same country only",
                            value=False,
                        ),
                    ],
                    className="d-flex flex-row gap-4 align-items-end "
                              "justify-content-start flex-nowrap border-1",
                ),

                # Scatterplot
                dcc.Graph(id="destination_scatterplot"),
            ]
        ),

        # Polar chart
        c.section_component(
            "destination-polar-section",
            "Alternative destinations by departure airport",
            dcc.Graph(id="destination_polar_chart"),
        ),
    ],
    className="flex-fill p-3 d-flex flex-column gap-3",
)

@callback(
    Output("explore-destination-filter", "options"),
    Output("explore-destination-filter", "value"),
    Input("explore-origin-filter", "value"),
    Input("explore-country-filter", "value"),
    State("explore-destination-filter", "value"),
)
def update_destination_options(starting_airports, country, current_destination):

    options = dm.build_destination_options(
        data.traffic_ds,
        data.airports,
        starting_airports or data.danish_airports
    )

    if country:
        options = [
            option for option in options
            if airport_countries.get(option) == country
        ]

    options = [
        {
            "label": destination_names.get(option, option),
            "value": option
        }
        for option in options
    ]

    values = [
        option["value"] if isinstance(option, dict) else option
        for option in options
    ]

    if current_destination in values:
        return options, current_destination

    if "LFPG" in values:
        return options, "LFPG"

    return options, values[0] if values else None

@callback(
    Output("destination_scatterplot", "figure"),
    Output("destination_polar_chart", "figure"),
    Input("explore-origin-filter", "value"),
    Input("explore-destination-filter", "value"),
    Input("explore-year-filter", "value"),
    Input("explore-month-filter", "value"),
    Input("explore-same-country-filter", "value"),
)
def update_destination_charts(
    starting_airports, destination, year, month, same_country,
):
    Input("explore-same-country-filter", "value"),

    radius = 500

    if destination is None or year is None or month is None:
        return go.Figure(), go.Figure()

    result = build_nearby_destinations(
        traffic_ds=data.traffic_ds,
        airports=data.airports,
        routes=data.routes,
        starting_airports=starting_airports or data.danish_airports,
        destination=destination,
        year=int(year),
        month=int(month),
        radius=radius
    )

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