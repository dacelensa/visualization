#Testing
import pandas as pd
from data import traffic_ds, airports, danish_airports
#run with: python -m analysis.RQ4

print(traffic_ds.head())
print(airports.head())
print(f"danish airports: {danish_airports}")

# testing filters
starting_airport = "EKCH"
destination = "LFPG"
year = 2018
month = 7

#finding where this destination is
target = airports.loc[destination]
print(target)
#name         Charles de Gaulle International Airport
#latitude                                    49.00896
#longitude                                   2.554117
#country                                           FR

#Get the coordinates seperately
latitude = target["latitude"]
longitude = target["longitude"]
print(latitude)
print(longitude)

#finding nearby airports (the numbers represents withing degrees) to the destination
latitude_range = 2
longitude_range = 3

nearby_airports = airports.loc[
    ((airports["latitude"] - latitude).abs() <= latitude_range)
    & ((airports["longitude"] - longitude).abs() <= longitude_range)
]

print(nearby_airports)