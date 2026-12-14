import pandas as pd
import data as d

def build_airport_traffic_for_year(
    year: int
) -> pd.DataFrame:
    directions = {"PAS_BRD_ARR": "Arrivals", "PAS_BRD_DEP": "Departures"}
    index = pd.MultiIndex.from_product(
        [list(dict.fromkeys(d.danish_airports)), list(directions.values())],
        names=["airport_code", "direction"],
    )

    selected = (
        d.traffic_ds["period"].str.startswith(f"{year}-")
        & d.traffic_ds["from_code"].isin(d.danish_airports)
        & d.traffic_ds["measure"].isin(directions)
    )
    rows = d.traffic_ds.loc[selected, ["from_code", "measure", "passengers"]].reset_index(
        drop=True
    )
    rows["direction"] = rows["measure"].map(directions)
    counts = rows.groupby(["from_code", "direction"])["passengers"].sum(min_count=1)
    return counts.reindex(index).fillna(0).astype("int").to_frame()

def build_airport_growth_per_year(airport_code: str) -> pd.DataFrame:
    baselineYear = d.year_filter_options[0]
    endYear = d.year_filter_options[-1]

    # Extract total traffic for airport
    total_traffic_for_airport = d.traffic_ds[
        (d.traffic_ds.index.get_level_values("from_code") == airport_code) &
        (d.traffic_ds["measure"] == "PAS_BRD")
    ]

    # Convert period to year column as integer
    total_traffic_for_airport["year"] = total_traffic_for_airport["period"].str[:4].astype(int)

    # Filter out years that are out of range
    total_traffic_for_airport = total_traffic_for_airport[
        total_traffic_for_airport["year"].between(baselineYear, endYear)
    ]

    # Do a sum / group by year column
    total_traffic_per_year = total_traffic_for_airport.groupby("year")["passengers"].sum().reset_index()

    # Get baseline (first) values
    baselineValue = total_traffic_per_year.loc[0, "passengers"]

    # Constuct the final data frame
    # Value in the row / baseline value * 100
    total_traffic_per_year["index"] = (total_traffic_per_year["passengers"] / baselineValue * 100).round(0)

    # Remove baseline year from the data set
    total_traffic_per_year = total_traffic_per_year[total_traffic_per_year["year"].ne(baselineYear)]

    return total_traffic_per_year
