import pandas as pd
from haversine import haversine, Unit

### CLEAN ANALYSIS CODE ###

def build_nearby_destinations(
    traffic_ds: pd.DataFrame,
    airports: pd.DataFrame,
    routes: pd.DataFrame,
    starting_airports: list[str],
    destination: str,
    year: int,
    month: int,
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

    filtered_traffic = traffic_ds.loc[
        (traffic_ds["from_code"].isin(starting_airports))
        & (traffic_ds["to_code"].isin(nearby_routes["to_code"]))
        & (traffic_ds["period"] == f"{year}-{month:02d}") #To display the date like xxxx-xx
        & (traffic_ds["measure"] == "PAS_BRD_DEP") #We only want departures therfore this measure is chosen
    ]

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