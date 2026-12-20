import pandas as pd
import numpy as np
from haversine import haversine_vector, Unit
from datasets.country_abbrev import abbrev_to_country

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
