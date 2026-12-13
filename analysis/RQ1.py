import pandas as pd


def build_airport_traffic_for_year(
    traffic_ds: pd.DataFrame, entry_airport_codes: list[str], year: int
) -> pd.DataFrame:
    directions = {"PAS_BRD_ARR": "Arrivals", "PAS_BRD_DEP": "Departures"}
    index = pd.MultiIndex.from_product(
        [list(dict.fromkeys(entry_airport_codes)), list(directions.values())],
        names=["airport_code", "direction"],
    )

    selected = (
        traffic_ds["period"].str.startswith(f"{year}-")
        & traffic_ds["from_code"].isin(entry_airport_codes)
        & traffic_ds["measure"].isin(directions)
    )
    rows = traffic_ds.loc[selected, ["from_code", "measure", "passengers"]].reset_index(
        drop=True
    )
    rows["direction"] = rows["measure"].map(directions)
    counts = rows.groupby(["from_code", "direction"])["passengers"].sum(min_count=1)
    return counts.reindex(index).fillna(0).astype("int").to_frame()
