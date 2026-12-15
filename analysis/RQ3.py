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




##################### Zita test
SEASONALITY_MEASURES = { # part of build_route_seasonality function
    "PAS_BRD": "seasonality_index_total",
    "PAS_BRD_ARR": "seasonality_index_arrivals",
    "PAS_BRD_DEP": "seasonality_index_departures",
}

def build_route_seasonality(
    traffic_ds: pd.DataFrame,
    airport_from: list[str], # takes only routes from these airports into account
    start_year: int | None = None,
    end_year: int | None = None,
    months: list[int] | None = None,
    measures: dict[str, str] = SEASONALITY_MEASURES,
) -> pd.DataFrame:
    """
    Seasonality index (st.dev / mean of monthly passengers) per route.
    start_year / end_year / months = None means all available data.
    If a period is selected, months without a report count as 0.
    If not, only months with reported data are used.
    Returns one row per (from_code, to_code) with one index column per measure,
    plus the average monthly passengers (total measure) for shading.
    """
    ### Take only filtered months into account, and fill missing months with 0 if start_year or end_year is specified
    fill_missing_months = start_year is not None or end_year is not None 
    if start_year is None:
        start_year = int(traffic_ds["period"].min()[:4])
    if end_year is None:
        end_year = int(traffic_ds["period"].max()[:4])
    if not months:
        months = list(range(1, 13))

    ### Create list of periods to filter on
    periods = [
        f"{year}-{month:02d}"
        for year in range(start_year, end_year + 1)
        for month in months
    ]
    # print(f"Filtering traffic_ds for periods: {periods}")

    ### Filter traffic_ds for selected periods, entry airports, and measures
    selected = (
        traffic_ds["period"].isin(periods)
        & traffic_ds["from_code"].isin(airport_from)
        & traffic_ds["measure"].isin(measures)
    )
    ###Keep only relevant columns
    rows = traffic_ds.loc[
        selected, ["from_code", "to_code", "measure", "period", "passengers"]
    ].reset_index(drop=True)
    # print(f"Filtered traffic_ds has {len(rows)} rows for {len(rows[['from_code', 'to_code']].drop_duplicates())} unique routes.")
    # print(f"Filtered traffic_ds head: \n{rows.head(5)}")

    ### Pivot table -- one row per route, one column per measure and period, fill missing months with 0
    monthly = rows.pivot_table(
        index=["from_code", "to_code"],
        columns=["measure", "period"],
        values="passengers",
        aggfunc="sum",
    )
    ### Ensure that all combinations of measures and periods are present
    ### This allows for consistent calculations of seasonality indices across all routes.
    columns = pd.MultiIndex.from_product(
        [list(measures), periods], names=["measure", "period"]
    )
    monthly = monthly.reindex(columns=columns)
    if fill_missing_months:
        monthly = monthly.fillna(0)
    # print(f"monthly:\n {monthly.head(5)}")

    result = pd.DataFrame(index=monthly.index)
    for measure, column_name in measures.items():
        mean = monthly[measure].mean(axis=1)  # NaNs are skipped
        std = monthly[measure].std(axis=1, ddof=0)
        result[column_name] = std / mean.where(mean.gt(0))

    result["avg_monthly_passengers"] = monthly["PAS_BRD"].mean(axis=1)
    # print(f"Result:\n {result.head(5)}")
    return result

##################################