#Testing
import pandas as pd
from data import traffic_ds, airports, danish_airports, routes
from haversine import haversine, Unit
import plotly.express as px
import numpy as np
#run with: python -m analysis.RQ4_test

#print(traffic_ds.head())
#print(airports.head())
#print(f"danish airports: {danish_airports}")

# testing filters
starting_airports = ["EKCH", "EKBI"]
destination = "LFPG"
year = 2018
month = 7

#finding where this destination is
target = airports.loc[destination]
#print(target)
#name         Charles de Gaulle International Airport
#latitude                                    49.00896
#longitude                                   2.554117
#country                                           FR

#Get the coordinates seperately
latitude = target["latitude"]
longitude = target["longitude"]
#print(latitude)
#print(longitude)

# Testing the routes dataframe
#print("ROUTES")
#print(routes.head())
#print(routes.columns)
#print(routes.shape)

# Filtering historical routes to the chosen danish airport
available_routes = routes.loc[
    routes["from_code"].isin(starting_airports)
].copy()

print("ar",available_routes.head())

## calculating the distances between the chosen destination and each possible destination
# - We already have the distances between the danish airports and the destinations, but we dont have the distances between the destination to destination

available_routes["distance_from_destination"] = available_routes.apply(
    lambda row: haversine(
        (latitude, longitude),
        (row["to_latitude"], row["to_longitude"]),
        Unit.KILOMETERS
    ), 
    axis=1
)

print(available_routes.head())
""" NEARBY DESTINATIONS
    from_code to_code  from_latitude  from_longitude  to_latitude  to_longitude  distance_km  distance_from_destination
99       EKCH    EBBR      55.617901          12.656    50.901402      4.484440   754.384268                 251.677982
100      EKCH    EBCI      55.617901          12.656    50.461963      4.459562   792.072232                 211.778124
130      EKCH    ELLX      55.617901          12.656    49.626845      6.212134   794.865758                 273.872598
169      EKCH    LFOB      55.617901          12.656    49.454399      2.112780   987.073296                  58.993082
170      EKCH    LFPG      55.617901          12.656    49.008960      2.554117  1003.843212                   0.000000
171      EKCH    LFPO      55.617901          12.656    48.729499      2.358963  1037.000131                  34.196188
"""
#we see here that we got the correct data since the distance to LFPG is 0 :)

#Filter destinations within a 300 km radius from the chosen destination
radius = 500
nearby_routes = available_routes.loc[available_routes["distance_from_destination"] <= radius]

nearby_routes = nearby_routes.copy()

nearby_routes["name"] = nearby_routes["to_code"].map(
    airports["name"]
)

print(nearby_routes[
    ["name", "distance_from_destination"]
].sort_values("distance_from_destination"))

nearby_routes["display_name"] = (
    nearby_routes["name"]
    .str.replace ("International", "")
    .str.replace ("Airport", "")
    .str.strip()
)

# Traffic ds for year, month and numbers of passengers.

filtered_traffic = traffic_ds.loc[
    (traffic_ds["from_code"].isin(starting_airports))
    & (traffic_ds["to_code"].isin(nearby_routes["to_code"]))
    & (traffic_ds["period"] == f"{year}-{month:02d}")
    & (traffic_ds["measure"] == "PAS_BRD_DEP") #We only want departures therfore this measure is chosen
]

print("\nFILTERED TRAFFIC")
print(filtered_traffic)

passenger_counts = filtered_traffic.reset_index(drop=True).groupby(
    ["from_code","to_code"]
)["passengers"].sum()

print("\nPASSENGER COUNTS")
print(passenger_counts)

result = nearby_routes.merge(
    passenger_counts,
    on=["from_code", "to_code"],
    how="inner"
)

print(result.to_string())

# Remove routes with no passengers
result = result.loc[result["passengers"] > 0].copy()

# Identify selected destination
result["destination_type"] = "Suggestion"

result.loc[
    result["to_code"] == destination,
    "destination_type"
] = "Selected"

print(result[[
    "display_name",
    "distance_from_destination",
    "passengers",
    "destination_type"
]])

result["plot_color"] = result["display_name"]

result.loc[
    result["to_code"] == destination,
    "plot_color"
] = "Selected"

analogous_palette = [
    "#34456B",
    "#4C78A8",  # blue
    "#5DA5A3",  # blue-green
    "#72B7B2",  # teal
    "#8CD17D",  # green
    "#B7E075",  # yellow-green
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

result["departure_code"] = result["from_code"].map(iata_codes)

# Create scatterplot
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

fig.show()

# Sector-based Polar Bubble Chart testing
polar_fig = px.scatter_polar(
    result,
    r="distance_from_destination",
    theta="departure_code",
    size="passengers",
    color="departure_code",
    hover_name="display_name",
    size_max=35

)
polar_fig.show()

polar_data = result.copy()

#get unique values from the column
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

sector_fig.show()

# Polar coordinates and evenly spaced angles inspiration:
# https://plotly.com/blog/polar-chart-guide/

# NumPy linspace documentation:
# https://numpy.org/doc/stable/reference/generated/numpy.linspace.html

# The sector based layout was customized