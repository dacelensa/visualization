from dash import html, dcc, register_page
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from analysis.RQ4 import build_nearby_destinations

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
register_page(__name__, path="/route-explore", name="route_explore")
layout = html.H1("Route exploration")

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
        result,
        x="distance_from_destination",
        y="passengers",
        color="plot_color",
        symbol="departure_code",
        hover_name="display_name",
        text="display_name",
        color_discrete_map={
            "Selected": "#664972"
        },
        color_discrete_sequence=analogous_palette,
        labels={
            "distance_from_destination": "Distance from selected destination (km)",
            "passengers": "Number of passengers",
            "departure_code": "Departure airport",
            "destination_type": "Destination type"
        },
        title="Explore alternative destinations",
        template="seaborn"
    )

    fig.update_traces(
        marker=dict(size=13, opacity=0.8),
        textposition="top center"
    )

    fig.update_layout(height=550)
    fig.update_layout(showlegend=False)

    return fig()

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

    return sector_fig()