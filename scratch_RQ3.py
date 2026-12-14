from networkx import display
import pandas as pd
import pandas as pd
import plotly.express as px
import data

# # ### traffic_data
# # print(data.traffic_data.keys())
# # print(list(data.traffic_data.values())[:5]) # Dictionary, not df, needs slicing to display first 5 items

# # ### traffic_ds
# print("traffic_ds")
# print(data.traffic_ds.head(5))
# ### from_code to_code  eurostat_key     period  measure  passengers from_code to_code
# ### EKAH      EGSS     DK_EKAH_UK_EGSS  2004-01  PAS_BRD        9384      EKAH    EGSS

# ### airport_data
# print("airport_data")
# print(data.airport_data.head(5))

# ### airports
# print("airports")
# print(data.airports.head(5))
# # print(data.airports.index.name)
# ### code name                                 latitude  longitude country
# ### BGSF Kangerlussuaq International Airport  67.010446 -50.715294      GL

# ### danish_airports
# print("danish_airports")
# print(data.danish_airports)


# ### create routes table -- distance between airports (A to B, and B to A are separate rows)
# from haversine import haversine_vector, Unit
# import numpy as np

# def build_routes_ds(
#         traffic_ds: pd.DataFrame, 
#         airports: pd.DataFrame
#         ) -> pd.DataFrame:
#     routes = traffic_ds[["from_code", "to_code"]].drop_duplicates().reset_index(drop=True)
#     coordinates = airports.reset_index()[["latitude", "longitude", "code"]]
#     routes = routes.merge(coordinates.rename(columns={
#         "latitude": "from_latitude", 
#         "longitude": "from_longitude"}), 
#         left_on="from_code", 
#         right_on="code", 
#         how="left").drop(columns=["code"])
#     ### add destination coordinates
#     routes = routes.merge(coordinates.rename(columns={
#         "latitude": "to_latitude", 
#         "longitude": "to_longitude"}), 
#         left_on="to_code",
#         right_on="code",
#         how="left").drop(columns=["code"])

#     ### drop rows with missing coordinates
#     routes = routes.dropna(subset=["from_latitude", "from_longitude", "to_latitude", "to_longitude"]).reset_index(drop=True)

#     ### add distance column
#     routes["distance_km"] = haversine_vector(
#         routes[["from_latitude", "from_longitude"]].to_numpy(),
#         routes[["to_latitude", "to_longitude"]].to_numpy(),
#         Unit.KILOMETERS)
#     return routes

### Use
routes_ds = data.routes
print(routes_ds.head(5))