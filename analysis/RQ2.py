import plotly.graph_objects as go
import data as d
import plotly.express as px

# Data preparation

#
def traffic_filter(airport_codes, year, month, measure):
    airport_filter = d.traffic_ds["from_code"].isin(airport_codes)
    measure_filter = d.traffic_ds["measure"] == measure
    year_filter = d.traffic_ds["period"].str[:4].astype(int) == year

    combined = airport_filter & measure_filter & year_filter

    if month is not None:
        month_filter = d.traffic_ds["period"].str[5:7].astype(int) == month
        combined = combined & month_filter

    filtered_traffic = d.traffic_ds[combined]
    return filtered_traffic

#
def route_data_preparation(airport_codes, year, month, measure):
    filtered_traffic = traffic_filter(airport_codes, year, month, measure)

    route_traffic = (
        filtered_traffic.reset_index(drop=True)
        .groupby(["from_code", "to_code"], as_index=False)
        ["passengers"]
        .sum()
    )

    route_data = route_traffic.merge(
        d.routes,
        on=["from_code", "to_code"],
        how="inner"
    )

    route_data = route_data[route_data["passengers"] > 0]

    return route_data

#calculate passenger range for the slider
def calculate_passenger_range(airport_codes, year, month, measure):
    route_data = route_data_preparation(airport_codes, year, month, measure)

    if route_data.empty:
        return 0, 0

    return 0, int(route_data["passengers"].max())


AIRPORT_COLORS = {
    "EKCH": px.colors.qualitative.Safe[4],      # Copenhagen
    "EKBI": px.colors.qualitative.Safe[3],      # Billund
    "EKYT": px.colors.qualitative.Safe[7],      # Aalborg
    "EKAH": px.colors.qualitative.Safe[8],      # Aarhus
    "EKRN": px.colors.qualitative.Safe[6],      # Bornholm
}

MEASURE_LABELS = {
    "PAS_BRD": "Total passengers",
    "PAS_BRD_ARR": "Arriving passengers",
    "PAS_BRD_DEP": "Departing passengers"
}

#Create most and least popular routes
def build_most_least_popular_routes(airport_codes, year, month, measure, passenger_range):
    df_flight_paths = route_data_preparation(airport_codes, year, month, measure)
    min_passengers, max_passengers = passenger_range

    # Filter min/max range
    df_flight_paths = df_flight_paths[
            (df_flight_paths['passengers'] >= min_passengers) & (df_flight_paths['passengers'] <= max_passengers)].reset_index(drop=True)

    # Top and bottom 5
    top_5 = df_flight_paths.nlargest(5, "passengers")
    bottom_5 = df_flight_paths.nsmallest(5, "passengers")

    return top_5, bottom_5

#Create a map
def build_route_map(airport_codes, year, month, measure, passenger_range):

##########
    df_airports = d.airports
    df_airports.head()

    df_flight_paths = route_data_preparation(airport_codes, year, month, measure)
    df_flight_paths.head()

    min_passengers, max_passengers = passenger_range
    
    df_flight_paths = df_flight_paths[
        (df_flight_paths['passengers'] >= min_passengers) & (df_flight_paths['passengers'] <= max_passengers)].reset_index(drop=True)

    fig = go.Figure()

    ####
    fig.add_trace(go.Scattergeo(
        lon = df_airports['longitude'],
        lat = df_airports['latitude'],
        hoverinfo = 'text',
        text = df_airports['name'],
        mode = 'markers',
        marker = dict(
            size = 2,
            color = 'rgb(255, 0, 0)',
            line = dict(
                width = 3,
                color = 'rgba(68, 68, 68, 0)'
            )
        )))

    for i in range(len(df_flight_paths)):

        airport_code= df_flight_paths['from_code'][i]
        from_name = df_airports.loc[airport_code, 'name']
        to_name = df_airports.loc[df_flight_paths['to_code'][i], 'name']
        passengers = df_flight_paths['passengers'][i]

    
        passenger_ratio = float(df_flight_paths['passengers'][i]) / float(df_flight_paths['passengers'].max())

        opacity = 1
        if passenger_ratio <= 0.35:
            opacity = 0.35
        elif passenger_ratio <= 0.75:
            opacity = .75

        fig.add_trace(
            go.Scattergeo(
                lon = [df_flight_paths['from_longitude'][i], df_flight_paths['to_longitude'][i]],
                lat = [df_flight_paths['from_latitude'][i], df_flight_paths['to_latitude'][i]],
                mode = 'lines',
                line = dict(width = 1,color = AIRPORT_COLORS[df_flight_paths['from_code'][i]]),
                opacity = opacity,
                hoverinfo = 'text',
                text = f"{from_name} - {to_name}<br>{MEASURE_LABELS[measure]}: {passengers:,}",
            )
        )

    fig.update_layout(
        title_text = 'Traffic routes<br>(Hover for airport names or connections)',
        showlegend = False,
        
    
        margin = dict(l=0, r=0, t=0, b=50),
        
        geo = dict(
            scope = 'world',
            projection_type = 'natural earth',
            projection_scale = 2,
            center_lat = 56,
            center_lon = 10,
            showland = True,
            #landcolor = 'rgb(243, 243, 243)',
            landcolor = "#e8e8e8",
            countrycolor = 'rgb(204, 204, 204)',
            showcountries = True,
            showframe = True,
            framecolor = 'rgb(204, 204, 204)',
            coastlinecolor = 'rgb(204, 204, 204)'
            
        ),
    )

    return fig


