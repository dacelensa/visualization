import pandas as pd
from haversine import haversine, Unit
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
### CLEAN ANALYSIS CODE ###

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

AIRPORT_COLORS = {
    "EKCH": px.colors.qualitative.Safe[4],
    "EKBI": px.colors.qualitative.Safe[3],
    "EKYT": px.colors.qualitative.Safe[7],
    "EKAH": px.colors.qualitative.Safe[8],
    "EKRN": px.colors.qualitative.Safe[6],
}

airport_color_map = {
    iata_codes[code]: color
    for code, color in AIRPORT_COLORS.items()
}

symbols = [
    "circle",
    "square",
    "diamond",
    "cross",
    "star",
    "triangle-up",
    "triangle-down",
    "x"
]

symbol_map = dict(zip(iata_codes.values(), symbols))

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
    radius: int = 500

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
    nearby_routes["country_name"] = nearby_routes["to_code"].map(
        airports["country_name"]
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
        color="departure_code",
        hover_name="display_name",
        text="display_name",
        color_discrete_map=airport_color_map,
        labels={
            "distance_from_destination": "Distance from selected destination (km)",
            "passengers": "Number of passengers",
            "departure_code": "Departure airport",
            "destination_type": "Destination type"
        },
        symbol="departure_code",
        symbol_map=symbol_map,
        
    )

    fig.update_traces(
        marker=dict(size=13, opacity=0.8),
        textposition="top center"
    )

    fig.update_traces(showlegend=False)
    for airport in plot_data["departure_code"].unique():
        fig.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                marker=dict(
                    symbol=symbol_map[airport],
                    color="gray",
                    size=13
                ),
                name=airport,
                showlegend=True
            )
        )

        fig.update_layout(
            height=550,
            showlegend=True,
            legend_title_text="Departure airport"
        )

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
            number_of_routes + 2 #2 extra angles are generated, so we can remove the start and end later without losing important angles
        )

        # Remove the sector boundaries, to prevent circles to appear across 2 different boundaries.
        angles = angles[1:-1]
        polar_data.loc[mask, "angle"] = angles

    print(polar_data[["departure_code", "display_name", "angle"]])
    sector_fig = px.scatter_polar(
        polar_data,
        r="distance_from_destination",
        theta="angle",
        size="passengers",
        color="departure_code",
        color_discrete_map=airport_color_map,
        size_max=35,
        hover_name="display_name",
        text="display_name",
        hover_data={
            "angle": False,
            "country_name": True,
            "distance_from_destination": ":.1f",
            "passengers": ":,",
            "departure_code": True
        },
        labels={
            "country_name": "Country",    
            "distance_from_destination": "Distance (km)",
            "passengers": "Passengers",
            "departure_code": "Departure airport"
        }
    )

    sector_fig.update_polars(
        radialaxis=dict(
            range=[0, radius],
            dtick=100,
            ticksuffix=" km",
            showgrid=True,
            gridcolor="#B0B0B0",
            gridwidth=1.5
        ),
        angularaxis=dict(
            tickmode="array",
            tickvals=[
                (i + 0.5) * sector_width
                for i in range(len(departures))
            ],
            ticktext=list(departures),
            showgrid=False,
            showline=True,
            linecolor="#B0B0B0",
            linewidth=1.5
        )
    )

    sector_fig.update_layout(height=620)
    sector_fig.update_traces(
        mode="markers+text",
        textposition="top center"
    )


    return sector_fig