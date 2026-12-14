from data import traffic_ds, airports, routes
from analysis.RQ4 import build_nearby_destinations

result = build_nearby_destinations(
    traffic_ds,
    airports,
    routes,
    starting_airports=["EKCH", "EKBI"],
    destination="LFPG",
    year=2018,
    month=7,
    radius=500
)

print(result.to_string())