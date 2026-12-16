# load --> model --> data --> RQ1, 2, 3, 4 -->
# pages(overview)--> components (dash layout) + main (dash app)
import pandas as pd
import numpy as np
import plotly.express as px

from analysis import data_modelling as dm

symbols = [
    "circle", 
    "square", 
    "diamond",
    "cross", 
    "star",
    "triangle-up",
    "triangle-down"]

def build_seasonality_scatter(
    traffic_ds: pd.DataFrame,
    routes: pd.DataFrame,
    airports: pd.DataFrame,
    danish_airports: list[str],
    start_year: int | None = None,
    end_year: int | None = None,
    months: list[int] | None = None,
    hide_busiest_airport: bool = False
    ):
    df = dm.build_merged_distance_seasonality_ds(
        traffic_ds, routes, airports, danish_airports, 
        start_year=start_year,
        end_year=end_year,
        months=months,
        hide_busiest_airport=hide_busiest_airport,
        )
    ###############???????
    if df.empty:
        return px.scatter(title="No routes found for the selected period")
    ###############???????
    airport_symbols = {
        airport: symbols[i % len(symbols)]
        for i, airport in enumerate(sorted(df["origin"].unique()))
        }
    df["log_passengers"] = np.log10(df["avg_monthly_passengers"].clip(lower=1))
    fig = px.scatter(
        df,
        x="distance_km",
        y="seasonality_index",
        color="log_passengers",
        symbol="origin",
        symbol_map=airport_symbols,
        category_orders={"origin": sorted(df["origin"].unique())},
        color_continuous_scale="Viridis_r",
        custom_data=["origin", "destination", "avg_monthly_passengers"],
        labels={
            "distance_km": "Distance (km)",
            "seasonality_index": "Seasonality index",
            "origin": "Origin",
        },
        title="Seasonality vs. distance per route from Danish airports",
    )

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
