import pandas as pd
from haversine import haversine, Unit
import numpy as np
import plotly.express as px

### CLEAN ANALYSIS CODE ###

# Colour palette
analogous_palette = [
    "#34456B",
    "#4C78A8",
    "#5DA5A3",
    "#72B7B2",
    "#8CD17D",
    "#B7E075",
    "#E0C775"
]

# Danish airport codes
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

### ANALYSIS ###

def build_nearby_destinations(
    traffic_ds: pd.DataFrame,
    airports: pd.DataFrame,
    routes: pd.DataFrame,
    starting_airports: list[str],
    destination: str,
    start_year: int,
    end_year: int,
    months: list[int] | None = None,
    radius: int = 400

) -> pd.DataFrame:

    target = airports.loc[destination]
    latitude = target["latitude"]
    longitude = target["longitude"]
    #Only available routes should be included
    available_routes = routes.loc[
        routes["from_code"].isin(starting_airports)
    ].copy()

    # Computing the distances, saving it in its own column
    available_routes["distance_from_destination"] = available_routes.apply(
        lambda row: haversine(
            (latitude, longitude),
            (row["to_latitude"], row["to_longitude"]),
            Unit.KILOMETERS
        ),
        axis=1
    )

    nearby_routes = available_routes.loc[available_routes["distance_from_destination"] <= radius]
    nearby_routes = nearby_routes.copy()
    nearby_routes["name"] = nearby_routes["to_code"].map(
        airports["name"]
    )

    #For display purposes
    nearby_routes["display_name"] = (
        nearby_routes["name"]
        .str.replace ("International", "")
        .str.replace ("Airport", "")
        .str.replace ("  ", " ")
        .str.strip()
    )

    #Extract year and month
    years = traffic_ds["period"].str[:4].astype(int)
    month_numbers = traffic_ds["period"].str[5:7].astype(int)

    #Filter traffic
    mask = (
        (traffic_ds["from_code"].isin(starting_airports))
        & (traffic_ds["to_code"].isin(nearby_routes["to_code"]))
        & (years.between(start_year, end_year))
        & (traffic_ds["measure"] == "PAS_BRD_DEP")
    )

    #Filter selected months
    if months:
        mask = mask & month_numbers.isin(months)

    filtered_traffic = traffic_ds.loc[mask]

    passenger_counts = filtered_traffic.reset_index(drop=True).groupby(
        ["from_code","to_code"]
    )["passengers"].sum()

    result = nearby_routes.merge(
    passenger_counts,
    on=["from_code", "to_code"],
    how="inner"
    )

    result = result.loc[result["passengers"] > 0].copy()
    result["destination_type"] = "Suggestion"

    result.loc[
        result["to_code"] == destination,
        "destination_type"
    ] = "Selected"

    return result

### SCATTER PLOT ###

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
        color_discrete_sequence=analogous_palette,
        labels={
            "distance_from_destination": "Distance from selected destination (km)",
            "passengers": "Number of passengers",
            "departure_code": "Departure airport",
            "destination_type": "Destination type"
        },
        
    )

    fig.update_traces(
        marker=dict(size=13, opacity=0.8),
        textposition="top center"
    )

    fig.update_layout(height=550)
    fig.update_layout(showlegend=False)

    return fig

### POLAR CHART ###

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