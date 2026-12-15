import analysis.data_modelling as dm
import analysis.data_loading as dl

# Import all data
traffic_data = dl.load_airport_traffic_json()

airport_data = dl.load_airports_csv()
airport_data = dm.normalize_airport_data(airport_data)

# Build data structures
airports = dm.build_airports_ds(traffic_data, airport_data)
# Usage:
# Single value: To get a single field for specific airport code, use airports.loc["EKBI", "name"] to get name of Billund airport
# Multiple values: To get multiple values, the second value is list of field names you want to get: airports.loc["EKBI", ["latitude", "longitude"]] to get latitude and longitude of Billund

danish_airports = dm.build_danish_airports_ds(airports)
# Usage: danish_airports[<index>]

traffic_ds = dm.build_traffic_ds(traffic_data)

routes = dm.build_route_dist_ds(traffic_ds, airports)

# Filter options
year_filter_options = dm.build_year_filter_options(traffic_ds)
month_filter_options = dm.build_month_filter_options(traffic_ds)
danish_airports_filter_options = dm.build_airport_filter_options(airports, danish_airports)
# Usage: Dictionary where key is airport code and value is airport name