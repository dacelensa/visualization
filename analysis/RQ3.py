# load --> model --> data --> RQ1, 2, 3, 4 -->
# pages(overview)--> components (dash layout) + main (dash app)
import pandas as pd
from plotly import data
import plotly.express as px
import plotly.graph_objects as go
from plotly.colors import sample_colorscale

passenger_thresholds = [1_000, 10_000, 100_000]

marker_symbols = [
    "circle", 
    "square", 
    "diamond",
    "cross", 
    "hexagon",
    "tirangle-up",
    "triangle-down"]



































# #### create scatterplot with distance on y axis, danish airport on x axis, plot routes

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
# build_seasonality_scatterplot(data.routes, data.airports, data.danish_airports)




# ### Combine seasonality data with distance data for plotting
# def build_route_scatter_ds(
#     traffic_ds: pd.DataFrame,
#     routes_ds: pd.DataFrame,
#     airports: pd.DataFrame,
#     entry_airport_codes: list[str],
#     start_year: int | None = None,
#     end_year: int | None = None,
#     months: list[int] | None = None,
# ) -> pd.DataFrame:
#     """
#     One row per route with distance, seasonality indices, average monthly passengers
#     and airport names. Same filter arguments as build_route_seasonality.
#     """
#     seasonality = build_route_seasonality_ds(
#         traffic_ds, entry_airport_codes, start_year, end_year, months
#     ).reset_index()
#     routes = seasonality.merge(
#         routes_ds[["from_code", "to_code", "distance_km"]],
#         on=["from_code", "to_code"],
#         how="inner",
#     )
#     routes["airport"] = routes["from_code"].map(airports["name"])
#     routes["destination"] = routes["to_code"].map(airports["name"])
#     return routes


