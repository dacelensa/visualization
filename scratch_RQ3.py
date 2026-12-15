from networkx import display
import pandas as pd
import pandas as pd
import plotly.express as px
import data

"""
check tables in data.py
"""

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

"""
Test functions
"""

from analysis.RQ3 import build_route_seasonality

all_months = build_route_seasonality(data.traffic_ds, data.danish_airports, 2021, 2024)
spring = build_route_seasonality(data.traffic_ds, data.danish_airports, 2020, 2024, [3, 4, 5])



#### create scatterplot with distance on y axis, danish airport on x axis, plot routes
# def build_seasonality_scatterplot(
#         routes_ds: pd.DataFrame,
#         airports: pd.DataFrame,
#         danish_airports: list[str],
# ) -> px.scatter:
#     # Filter routes for Danish airports
#     filtered_routes = routes_ds[routes_ds["from_code"].isin(danish_airports)]

#     # Merge with airports DataFrame to get airport names
#     merged_routes = filtered_routes.merge(
#         airports[["name", "latitude", "longitude"]],
#         left_on="from_code",
#         right_index=True,
#         how="left",
#     )

#     # Create scatter plot
#     fig = px.scatter(
#         merged_routes,
#         x="name",
#         y="distance_km",
#         color="to_code",
#         hover_data=["from_code", "to_code", "distance_km"],
#         labels={"name": "Danish Airport", "distance_km": "Distance (km)", "to_code": "Destination Airport"},
#         title="Routes from Danish Airports with Distance",
#     )

#     return fig

# fig = build_seasonality_scatterplot(data.routes, data.airports, data.danish_airports)
# # fig.show()