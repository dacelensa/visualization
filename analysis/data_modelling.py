import pandas as pd
import numpy as np
from haversine import haversine_vector, Unit

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent / "data"))
from country_abbrev import abbrev_to_country

USED_AIRPORT_CODES = ["EKCH", "EKBI", "EKYT", "EKAH", "EKRN"]

def normalize_airport_data(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.rename(
            columns={
                "ident": "code",
                "latitude_deg": "latitude",
                "longitude_deg": "longitude",
                "iso_country": "country",
            }
        )
        .set_index("code")
        .astype({"latitude": "float64", "longitude": "float64"})
    )


def build_airports_ds(traffic_ds: dict, airports_ds: pd.DataFrame):
    """
    Returns one row per airport, indexed by airport code
    @param traffic_ds: Traffic from Eurostat
    @param airports_ds: airports dataset from airports.csv
    @return: Returns a data frame with airport code as index and airport information as columns.
    """
    # Mapping of known airport codes from airports.csv dataset to eurostat dataset
    AIRPORT_CODE_LOOKUP_MAP = {"EDDT": "DE-0876", "LGAT": "GR-0098"}

    routes = traffic_ds["dimension"]["airp_pr"]["category"]["label"]
    airport_codes = set()

    # Extract airport codes of all airports from Eurostat dataset
    for key in routes.keys():
        # The key is always in this format: <CountryCode>_<AirportCode>_<CountryCode>_<AirportCode>
        split_key = key.split("_")
        from_airport_code = split_key[1]
        to_airport_code = split_key[3]
        # For each airport code, verify if it's already represented in list of known airport codex
        airport_codes.add(from_airport_code)
        airport_codes.add(to_airport_code)

    # There is some inconsistency between Eurostat airport codes and our airports.csv dataset
    # To consolidate this, do a second look-up
    resolved_codes = {}

    for code in sorted(airport_codes):
        csv_code = code
        if code not in airports_ds.index:
            csv_code = AIRPORT_CODE_LOOKUP_MAP.get(code, code)
        if csv_code in airports_ds.index:
            resolved_codes[code] = csv_code

    airports = airports_ds.loc[list(resolved_codes.values())].copy()
    airports.index = pd.Index(list(resolved_codes), name="code")

    # Sanity check: Verify that all airport codes are present and we have all information
    missing_codes = airport_codes - set(airports.index)

    if missing_codes:
        print(
            f"[Warning] Some airport codes are missing: {', '.join(sorted(missing_codes))}"
        )

    # Add country names based on ISO country codes
    airports["country_name"] = airports["country"].map(abbrev_to_country)

    return airports


def build_danish_airports_ds(airports_ds: pd.DataFrame) -> list[str]:
    return airports_ds.loc[airports_ds["country"].eq("DK") & airports_ds.index.isin(USED_AIRPORT_CODES)].index.tolist()


def build_traffic_ds(traffic_ds: dict) -> pd.DataFrame:
    """
    Decode one row per reported observation, indexed by origin and destination.
    """
    dimension_names = traffic_ds["id"]
    dimension_values = []

    for dimension_name in dimension_names:
        dimension_value = traffic_ds["dimension"][dimension_name]["category"]["index"]
        dimension_values.append(sorted(dimension_value, key=dimension_value.get))

    # Build MultiIndex
    # The MultiIndex is a cartesian product of all dimensions with corresponding dimension names
    idx = pd.MultiIndex.from_product(dimension_values, names=dimension_names)

    # Take all values from JSON and create a Series - instead of having a key-value
    # dictionary, this gives us a one-dimensional array with an associated index.
    values = pd.Series(traffic_ds["value"], name="passengers", dtype="int")

    # Map the numeric indices to their corresponding dimension combinations
    # in the MultiIndex, preserving the original positions of the values.
    values.index = idx.take(values.index.astype(int))

    # Take the values and turn the into a table with one row per observation.
    # Each row contains the Eurostat route key, period, measure and passenger count.
    observations = values.reset_index().rename(
        columns={
            "airp_pr": "eurostat_key",
            "time": "period",
            "tra_meas": "measure",
        }
    )[["eurostat_key", "period", "measure", "passengers"]]

    # Get airport code for both Arrival and Departure airports from Eurostat key
    # The Eurostat key is formatted like this: <country-code>_<airport-code-from>_<country_code>_<airport-code-to>
    route_parts = (
        observations["eurostat_key"]
        .str.replace(" ", "_", regex=False)
        .str.split("_", expand=True)
        .reindex(columns=[1, 3])
    )
    observations[["from_code", "to_code"]] = route_parts

    # Set Arrival and Destination airport codes as index of the table
    # This will allow us to search through the data set either by arrival airport code, destination airport code, or both (and find pairs)
    return observations.set_index(["from_code", "to_code"], drop=False).sort_index()


def build_year_filter_options(traffic_ds: pd.DataFrame) -> list[int]:
    """
    Returns a sorted list of year options.
    """
    year_min = 2014
    year_max = 2024
    traffic_years = traffic_ds["period"].str[:4].astype(int)
    return sorted(
        traffic_years[traffic_years.between(year_min, year_max)].unique().tolist()
    )

def build_month_filter_options(traffic_ds: pd.DataFrame) -> list[int]:
    """
    Returns a sorted list of month options.
    """
    traffic_months = traffic_ds["period"].str[5:7].astype(int)
    return sorted(
        traffic_months.unique().tolist()
        )

def build_airport_filter_options(airports_ds: pd.DataFrame, danish_airports: list[str]) -> dict:
    """
    Returns a dictionary of Danish airport options, where key is the airport code and the value is the name of the airport.
    """
    return airports_ds.loc[danish_airports, "name"].sort_values().to_dict()

def build_destination_country_filter_options(traffic_ds: pd.DataFrame, airports_ds: pd.DataFrame, origin_airports: list[str]) -> list[dict]:
    """
    Label = country name, value = country code.
    """
    codes = traffic_ds.loc[traffic_ds["from_code"].isin(origin_airports),"to_code"].dropna().unique()
    countries = (airports_ds["country_name"].reindex(codes).dropna().unique())

    return [{"label": country, "value": country} for country in sorted(countries)]

def build_route_dist_ds(
        traffic_ds: pd.DataFrame, 
        airports: pd.DataFrame
        ) -> pd.DataFrame:
    """
    Returns one row per route and calculates the distance between airports
    """
    routes = traffic_ds[["from_code", "to_code"]].drop_duplicates().reset_index(drop=True)
    coordinates = airports.reset_index()[["latitude", "longitude", "code"]]
    routes = routes.merge(coordinates.rename(columns={
        "latitude": "from_latitude", 
        "longitude": "from_longitude"}), 
        left_on="from_code", 
        right_on="code", 
        how="left").drop(columns=["code"])
    ### add destination coordinates
    routes = routes.merge(coordinates.rename(columns={
        "latitude": "to_latitude", 
        "longitude": "to_longitude"}), 
        left_on="to_code",
        right_on="code",
        how="left").drop(columns=["code"])

    ### drop rows with missing coordinates
    routes = routes.dropna(subset=["from_latitude", "from_longitude", "to_latitude", "to_longitude"]).reset_index(drop=True)

    ### add distance column
    routes["distance_km"] = haversine_vector(
        routes[["from_latitude", "from_longitude"]].to_numpy(),
        routes[["to_latitude", "to_longitude"]].to_numpy(),
        Unit.KILOMETERS)
    return routes

def build_route_seasonality_ds(
    traffic_ds: pd.DataFrame,
    airport_from: list[str], # takes only routes from these airports into account
    start_year: int | None = None,
    end_year: int | None = None,
    months: list[int] | None = None,
    hide_busiest_airport: bool = False,
) -> pd.DataFrame:
    """
    Calculate seasonality idx based on the selected period per route

    Seasonality index = st.dev / mean) of monthly passengers per route.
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
        & traffic_ds["measure"].eq("PAS_BRD") 
    )

    filtered_traffic = traffic_ds.loc[selected].copy().reset_index(drop=True)
    if hide_busiest_airport:
        totals = filtered_traffic.groupby("from_code")["passengers"].sum()
        if not totals.empty:
            busiest_airport = totals.idxmax()
            filtered_traffic = filtered_traffic.loc[
                filtered_traffic["from_code"] != busiest_airport
            ]

    ###Keep only relevant columns
    rows = filtered_traffic[
        ["from_code", "to_code", "period", "passengers"]
    ].reset_index(drop=True)
    # print(f"Filtered traffic_ds has {len(rows)} rows for {len(rows[['from_code', 'to_code']].drop_duplicates())} unique routes.")
    # print(f"Filtered traffic_ds head: \n{rows.head(5)}")

    ### Pivot table -- one row per route, one column per measure and period, fill missing months with 0
    monthly = rows.pivot_table(
        index=["from_code", "to_code"],
        columns=["period"],
        values="passengers",
        aggfunc="sum",
    ).reindex(columns=periods)
    if fill_missing_months:
        monthly = monthly.fillna(0)
    # print(f"monthly:\n {monthly.head(5)}")
    
    mean = monthly.mean(axis=1)
    route_seasonality = pd.DataFrame(
        {
            "avg_monthly_passengers": mean,
            "seasonality_index": monthly.std(axis=1, ddof=0) / mean.where(mean.gt(0)),
        }
    ).reset_index()
    
    # print(f"route_seasonality:\n {route_seasonality.head(5)}")
    return route_seasonality

#%% ### DS for seasonality (scatterplot)
def build_merged_distance_seasonality_ds(
    traffic_ds: pd.DataFrame,
    routes: pd.DataFrame,
    airports: pd.DataFrame,
    danish_airports: list[str],
    start_year: int | None = None,
    end_year: int | None = None,
    months: list[int] | None = None,
    hide_busiest_airport: bool = False,

    ):
    ### For each route, calc seasonality for the user-selected time period
    seasonality = build_route_seasonality_ds(
        traffic_ds,
        airport_from=danish_airports,
        start_year=start_year,
        end_year=end_year,
        months=months,
        hide_busiest_airport=hide_busiest_airport
    )
    ### For each route, add distance info
    merged_df = seasonality.merge(
        routes[["from_code", "to_code", "distance_km"]],
        on=["from_code", "to_code"],
        how="inner",
    )
    # print(merged_df.head(5))

    merged_df["origin"] = merged_df["from_code"].map(airports["name"])
    merged_df["destination"] = merged_df["to_code"].map(airports["name"])
    merged_df = merged_df.sort_values("avg_monthly_passengers")

    return merged_df

#%% ### DS for seasonality (colorpleth and line chart)
def build_route_monthly_ds(
    traffic_ds: pd.DataFrame,
    routes: pd.DataFrame,
    airports: pd.DataFrame,
    origin_airports: list[str] | str,
    destinations: list[str] | None = None,
    start_year: int | None = None,
    end_year: int | None = None,
    months: list[int] | None = None,
    top_n: int | None = 10,
) -> pd.DataFrame:
    """
    Returns one row per route and month (long format) for the selected origin airport(s).

    destinations = None means all destinations. If destinations are given, exactly those are shown.
    top_n = keep only the n routes with the most passengers in the selected period
            (only used when no destinations are given; None = no limit).
    start_year / end_year / months = None means all available data.
    Months without a report have no row.
    """
    if isinstance(origin_airports, str):
        origin_airports = [origin_airports]
    if start_year is None:
        start_year = int(traffic_ds["period"].min()[:4])
    if end_year is None:
        end_year = int(traffic_ds["period"].max()[:4])
    if not months:
        months = list(range(1, 13))

    periods = [
        f"{year}-{month:02d}"
        for year in range(start_year, end_year + 1)
        for month in months
    ]

    selected = (
        traffic_ds["measure"].eq("PAS_BRD")
        & traffic_ds["period"].isin(periods)
        & traffic_ds["from_code"].isin(origin_airports)
    )
    if destinations:
        selected &= traffic_ds["to_code"].isin(destinations)

    rows = (
        traffic_ds.loc[selected, ["from_code", "to_code", "period", "passengers"]]
        .reset_index(drop=True)  # traffic_ds has from_code/to_code as index AND as columns, which makes groupby ambiguous
        .groupby(["from_code", "to_code", "period"], as_index=False)["passengers"]
        .sum()
    )

    ### Add distance (routes without a known distance are left out)
    rows = rows.merge(
        routes[["from_code", "to_code", "distance_km"]],
        on=["from_code", "to_code"],
        how="inner",
    )

    ### Keep the n busiest routes
    if top_n and not destinations:
        busiest = (
            rows.groupby(["from_code", "to_code"])["passengers"]
            .sum()
            .nlargest(top_n)
            .reset_index()[["from_code", "to_code"]]
        )
        rows = rows.merge(busiest, on=["from_code", "to_code"], how="inner")

    ### Names, labels and dates
    rows["origin"] = rows["from_code"].map(airports["name"])
    rows["destination"] = rows["to_code"].map(airports["name"]).fillna(rows["to_code"])
    rows["route"] = rows["origin"] + " → " + rows["destination"]
    duplicated = rows.groupby("route")["to_code"].transform("nunique").gt(1)  # two destinations with the same name
    rows.loc[duplicated, "route"] += " [" + rows.loc[duplicated, "to_code"] + "]"
    rows["route_label"] = rows["route"] + " (" + rows["distance_km"].round().astype(int).map("{:,}".format) + " km)"
    rows["date"] = pd.to_datetime(rows["period"] + "-01")

    return rows.sort_values(["distance_km", "route", "date"]).reset_index(drop=True)
