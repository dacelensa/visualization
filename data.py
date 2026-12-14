import analysis.data_modelling as dm
import analysis.data_loading as dl

# Import all data
traffic_data = dl.load_airport_traffic_json()

airport_data = dl.load_airports_csv()
airport_data = dm.normalize_airport_data(airport_data)

# Build data structures
airports = dm.build_airports_ds(traffic_data, airport_data)
# Usage: airports.loc["AIRPORT_CODE", "FIELD_NAME" | ["FIELD_NAME_1", "FIELD_NAME_2"]]

danish_airports = dm.build_danish_airports_ds(airports)
# Usage: danish_airports[<index>]

traffic_ds = dm.build_traffic_ds(traffic_data)

routes = dm.build_routes_ds(traffic_ds, airports)