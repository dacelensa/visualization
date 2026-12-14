#Testing
import pandas as pd
from data import traffic_ds, airports, danish_airports, routes
#run with: python -m analysis.RQ4

#print(traffic_ds.head())
#print(airports.head())
#print(f"danish airports: {danish_airports}")

# testing filters
starting_airport = "EKCH"
destination = "LFPG"
year = 2018
month = 7

#finding where this destination is
target = airports.loc[destination]
#print(target)
#name         Charles de Gaulle International Airport
#latitude                                    49.00896
#longitude                                   2.554117
#country                                           FR

#Get the coordinates seperately
latitude = target["latitude"]
longitude = target["longitude"]
#print(latitude)
#print(longitude)

# Testing the routes dataframe
#print("ROUTES")
#print(routes.head())
#print(routes.columns)
#print(routes.shape)

# Filtering historical routes to the chosen danish airport
available_routes = routes.loc[
    routes["from_code"] == starting_airport
].copy()

print("ar",available_routes.head())