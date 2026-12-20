# load --> model --> data --> RQ1, 2, 3, 4 -->
# pages(overview)--> components (dash layout) + main (dash app)
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.colors import sample_colorscale
from analysis import data_modelling as dm

symbols = [
    "circle", 
    "square", 
    "diamond",
    "cross", 
    "star",
    "triangle-up",
    "triangle-down"]


def build_airport_symbols(airports: pd.DataFrame, danish_airports: list[str]) -> dict[str, str]:
    """
    Fixed shape per Danish airport (key = airport name), so an airport has the same shape in every chart,
    whatever the filters are. Use the same dict in the scatter plot, the line chart, ...
    """
    names = sorted(airports.loc[danish_airports, "name"])
    return {name: symbols[i % len(symbols)] for i, name in enumerate(names)}


#%% Scatterplot
def build_seasonality_scatter(
    traffic_ds: pd.DataFrame,
    routes: pd.DataFrame,
    airports: pd.DataFrame,
    danish_airports: list[str],
    start_year: int | None = None,
    end_year: int | None = None,
    months: list[int] | None = None,
    hide_busiest_airport: bool = False,
    destinations: list[str] | None = None,
    airport_symbols: dict[str, str] | None = None,
    ):

    if airport_symbols is None:
        airport_symbols = build_airport_symbols(airports, danish_airports)

    df = build_merged_distance_seasonality_ds(
        traffic_ds, routes, airports, danish_airports, 
        start_year=start_year,
        end_year=end_year,
        months=months,
        hide_busiest_airport=hide_busiest_airport,
        )
    if destinations:
        df = df.loc[df["to_code"].isin(destinations)].copy()
    if df.empty:
        return px.scatter(title="No routes found for the selected period")

    df["log_passengers"] = np.log10(df["avg_monthly_passengers"].clip(lower=1))
    fig = px.scatter(
        df,
        x="distance_km",
        y="seasonality_index",
        color="log_passengers",
        symbol="origin",
        symbol_map= airport_symbols,
        category_orders={"origin": sorted(df["origin"].unique())},
        color_continuous_scale="Viridis_r",
        custom_data=["origin", "destination", "avg_monthly_passengers"],
        labels={
            "distance_km": "Distance (km)",
            "seasonality_index": "Seasonality index",
            "origin": "Origin",
        },
        #title="Seasonality vs. distance per route from Danish airports",
        #subtitle= "Seasonality idx = st.dev/mean of monthly passengers",
        # Seasonality idx = st.dev/mean of monthly passengers.
        # High index means more passengers are concentrated in a few months.
        # Low index close to zero mean same number of passengers every month
    )
    fig.add_annotation(
            text= "ⓘ",
            xref="paper",
            yref="paper",
            x=0.99,
            y=0.99,
            showarrow=False,
            font=dict(size=20, color="gray"),
            hovertext=(
                "Seasonality index = standard deviation / mean "
                "of monthly passengers.<br>"
                "High values indicate seasonal concentration; "
                "low values indicate more evenly distributed traffic."
            ),
            hoverlabel=dict(bgcolor="white", font_size=12),
    ),

    fig.update_traces(
        marker=dict(size=8, opacity=0.9, line=dict(width=0.5, color="#333333")),
        hovertemplate=(
            "<b>%{customdata[0]}</b> → %{customdata[1]}<br>"
            "Distance: %{x:,.0f} km<br>"
            "Seasonality index: %{y:.2f}<br>"
            "Avg. monthly passengers: %{customdata[2]:,.0f}"
            "<extra></extra>"
        ),
    )

    # Colourbar shows real passenger numbers instead of log10 values
    lo, hi = df["log_passengers"].min(), df["log_passengers"].max()
    ticks = [v for v in range(int(np.floor(lo)), int(np.ceil(hi)) + 1)]
    labels = {0: "1", 1: "10", 2: "100", 3: "1k", 4: "10k", 5: "100k", 6: "1M", 7: "10M"}
    fig.update_layout(
        coloraxis_colorbar=dict(
            title="Avg. monthly<br>passengers",
            tickvals=ticks,
            ticktext=[labels[t] for t in ticks],
            y=0, yanchor="bottom", len=0.55,  # colourbar in the lower part, legend above it
        ),
        legend=dict(
            title_text="Danish airport<br><sup>Click to show/hide, double-click to isolate</sup>", 
            y=1, yanchor="top"),
        plot_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EEEEEE", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#EEEEEE", zeroline=False)
    return fig

#%% Heatmap
def build_route_heatmap(
    df: pd.DataFrame,
    sort_by: str = "passengers",
    log_scale: bool = False,
):
    """
    df = output of build_route_monthly_ds.
    x = year-month, y = route, colour = passengers per month (darker = more passengers).
    sort_by = "passengers" (busiest route on top) or "distance" (shortest route on top).
    log_scale = True uses a logarithmic colour scale (useful when one route is much bigger than the rest).
    Grey cells = month not reported / not selected.
    """
    if df.empty:
        return px.scatter(title="No routes found for the selected filters")

    info = df.groupby("route_label").agg(total=("passengers", "sum"), distance=("distance_km", "first"))
    if sort_by == "distance":
        order = info.sort_values("distance").index
    else:
        order = info.sort_values("total", ascending=False).index

    periods = sorted(df["period"].unique())
    matrix = (
        df.pivot_table(index="route_label", columns="period", values="passengers", aggfunc="sum")
        .reindex(index=order, columns=periods)
    )

    z = np.log10(matrix.clip(lower=1)) if log_scale else matrix
    colorbar = dict(title="Passengers<br>per month")
    if log_scale:
        lo, hi = int(np.floor(np.nanmin(z.values))), int(np.ceil(np.nanmax(z.values)))
        names = {0: "1", 1: "10", 2: "100", 3: "1k", 4: "10k", 5: "100k", 6: "1M", 7: "10M"}
        colorbar.update(tickvals=list(range(lo, hi + 1)), ticktext=[names[v] for v in range(lo, hi + 1)])

    fig = go.Figure(
        go.Heatmap(
            z=z.values,
            x=periods,
            y=list(matrix.index),
            customdata=matrix.values,
            colorscale="Viridis_r",  # darker = more passengers
            colorbar=colorbar,
            hoverongaps=False,
            hovertemplate="<b>%{y}</b><br>%{x}<br>Passengers: %{customdata:,.0f}<extra></extra>",
            xgap=1,
            ygap=1,
        )
    )
    step = max(1, len(periods) // 24)  # at most ~24 labels on the x axis
    fig.update_layout(
        # title="Monthly passengers per route",
        xaxis=dict(type="category", tickmode="array", tickvals=periods[::step], tickangle=-45, title="Year-month"),
        yaxis=dict(type="category", autorange="reversed", title=""),
        plot_bgcolor="#EDEDED",
        height=max(400, 24 * len(matrix) + 180),
    )
    return fig


# UNUSED %% Line chart # Keep to describe as alternative visual explored
def build_route_line_chart(
    df: pd.DataFrame,
    airport_symbols: dict[str, str],
    color_by: str = "route",
):
    """
    df = output of build_route_monthly_ds.
    x = month, y = passengers per month, one line per route, marker shape = origin airport (same as the scatter plot).

    Distance is added in three ways:
      - routes are listed in the legend from the shortest to the longest distance
      - the distance is part of the legend label and the hover text
      - color_by="distance" colours the lines by distance (colourbar), color_by="route" gives every route its own colour
    Months that are not selected / not reported are gaps in the line.
    """
    if df.empty:
        return px.scatter(title="No routes found for the selected filters")

    routes = df.drop_duplicates(["from_code", "to_code"]).sort_values("distance_km")
    all_months = pd.date_range(df["date"].min(), df["date"].max(), freq="MS")
    d_min, d_max = routes["distance_km"].min(), routes["distance_km"].max()
    palette = px.colors.qualitative.D3

    fig = go.Figure()
    for i, route in enumerate(routes.itertuples()):
        monthly = (
            df.loc[df["from_code"].eq(route.from_code) & df["to_code"].eq(route.to_code)]
            .set_index("date")["passengers"]
            .reindex(all_months)  # missing months become NaN = gap in the line
        )
        if color_by == "distance":
            share = (route.distance_km - d_min) / (d_max - d_min) if d_max > d_min else 0
            color = sample_colorscale("Viridis", [share])[0]
        else:
            color = palette[i % len(palette)]

        fig.add_trace(
            go.Scatter(
                x=all_months,
                y=monthly.values,
                mode="lines+markers",
                name=route.route_label,
                text=[route.route] * len(all_months),
                customdata=np.full(len(all_months), route.distance_km),
                line=dict(color=color, width=1.5),
                marker=dict(
                    symbol=airport_symbols.get(route.origin, "circle"),
                    size=3,
                    color=color,
                    line=dict(width=0.5, color="#333333"),
                ),
                connectgaps=False,
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "%{x|%B %Y}<br>"
                    "Passengers: %{y:,.0f}<br>"
                    "Distance: %{customdata:,.0f} km"
                    "<extra></extra>"
                ),
            )
        )

    if color_by == "distance":
        # Invisible trace that only draws the colourbar
        fig.add_trace(
            go.Scatter(
                x=[None], y=[None], mode="markers", showlegend=False, hoverinfo="skip",
                marker=dict(
                    colorscale="Viridis", cmin=d_min, cmax=d_max, color=[d_min],
                    showscale=True,
                    colorbar=dict(title="Distance (km)", orientation="h", x=0.4, xanchor="center", y=-0.28, yanchor="top", len=0.6, thickness=12),
                ),
            )
        )

    fig.update_layout(
        title="Monthly passengers per route",
        xaxis_title="Month",
        yaxis_title="Passengers per month",
        legend=dict(
            title_text="Route (shortest to longest)<br><sup>Click to show/hide, double-click to isolate</sup>",
            y=1, yanchor="top",
        ),
        plot_bgcolor="white",
        hovermode="closest",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EEEEEE", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#EEEEEE", zeroline=False, rangemode="tozero")
    return fig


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

    ### Pivot table -- one row per route, one column per measure and period, fill missing months with 0
    monthly = rows.pivot_table(
        index=["from_code", "to_code"],
        columns=["period"],
        values="passengers",
        aggfunc="sum",
    ).reindex(columns=periods)
    if fill_missing_months:
        monthly = monthly.fillna(0)

    mean = monthly.mean(axis=1)
    route_seasonality = pd.DataFrame(
        {
            "avg_monthly_passengers": mean,
            "seasonality_index": monthly.std(axis=1, ddof=0) / mean.where(mean.gt(0)),
        }
    ).reset_index()
    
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
