# load --> model --> data --> RQ1, 2, 3, 4 -->
# pages(overview)--> components (dash layout) + main (dash app)

from networkx import display
import pandas as pd
import plotly.express as px
import data
from haversine import haversine_vector, Unit
import numpy as np
from analysis import data_modelling as dm

"""
Test functions
"""

routes_with_distances = data.routes
# print(routes_with_distances.head(5))
route_seasonality = dm.build_route_seasonality_ds(data.traffic_ds, data.danish_airports)
route_seasonality2 = dm.build_route_seasonality_ds(data.traffic_ds, data.danish_airports, 2010, 2015)
route_seasonality3 = dm.build_route_seasonality_ds(data.traffic_ds, data.danish_airports, 2014, 2015, [1, 2, 12]) 
# print(route_seasonality.head(5))
# print(route_seasonality2.head(5))
# print(route_seasonality3.head(5))
# print(f"danish airports: {data.danish_airports}")
