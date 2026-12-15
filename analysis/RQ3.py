# load --> model --> data --> RQ1, 2, 3, 4 -->
# pages(overview)--> components (dash layout) + main (dash app)
import pandas as pd
import pandas as pd
import plotly.express as px
import data

#### create scatterplot with distance on y axis, danish airport on x axis, plot routes

def build_seasonality_scatterplot(
        routes_ds: pd.DataFrame,
        airports: pd.DataFrame,
        danish_airports: list[str],
) -> px.scatter:
    # Filter routes for Danish airports
    filtered_routes = routes_ds[routes_ds["from_code"].isin(danish_airports)]

    # Merge with airports DataFrame to get airport names
    merged_routes = filtered_routes.merge(
        airports[["name", "latitude", "longitude"]],
        left_on="from_code",
        right_index=True,
        how="left",
    )

    # Create scatter plot
    fig = px.scatter(
        merged_routes,
        x="name",
        y="distance_km",
        color="to_code",
        hover_data=["from_code", "to_code", "distance_km"],
        labels={"name": "Danish Airport", "distance_km": "Distance (km)", "to_code": "Destination Airport"},
        title="Routes from Danish Airports with Distance",
    )

    return fig

build_seasonality_scatterplot(data.routes, data.airports, data.danish_airports)