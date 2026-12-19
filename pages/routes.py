from dash import html, register_page, callback, Input, Output, dcc
import data as d
import components as c
from analysis.RQ2 import build_route_map, calculate_passenger_range
from analysis.RQ3 import build_seasonality_scatter, build_airport_symbols
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")
titleClassName = "fw-bold fs-3 mb-2"
register_page(__name__, path="/routes", name="Routes Map")

EXPLANATION = [
    html.P("Seasonality idx = st.dev/mean of monthly passengers.",className="mb-1"),
    html.P("High index means more passengers are concentrated in a few months.",className="mb-1"),
    html.P("Low index close to zero mean same number of passengers every month.",className="mb-1"),
    ]

layout = html.Div([
    c.section_component(
        "route_map_section",
        "Passenger traffic routes",
             dcc.Graph(id="route_map"),
             
        filters=[
            c.filter_component(
                "airport-filter", 
                "Airport", 
                d.danish_airports_filter_options,
                d.danish_airports,
                multi=True,
                clearable=True
            ),
            c.filter_component(
                "year-filter", 
                "Year", 
                d.year_filter_options,
                d.year_filter_options[-1]
            ),
           
            
            html.Div([
                html.Label("Passenger volume",style={"margin-top": "10px", "margin-bottom": "10px"}),
            
                
                dcc.RangeSlider(
                    id='passenger-slider',
                    min=0,
                    max=1,
                    step=1,
                    value=[0, 1],
                    tooltip={
                        "placement": "top",
                        "always_visible": True,
                        "style": {"color": "LightSteelBlue", "fontSize": "10px"},
                    }
                    
                ), 
                
            ], style = {"width": "800px"}),
            

            
        ]
    ),
    c.section_component(
        "seasonality_scatter_section",
        "Seasonality and distance",
        # Textbox
        c.info_box_component("", EXPLANATION),
        dcc.Graph(id="seasonality_scatter"),
        ),
    ],
className="flex-fill p-3 d-flex flex-column gap-3"
)


### RQ2

# 1st callback for setting the range slider max value based on passengers
@callback(
    Output("passenger-slider", "max"),
    Output("passenger-slider", "value"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
)

def update_passenger_slider(airport_codes, year):
    pasenger_range = calculate_passenger_range(airport_codes, year, None, "PAS_BRD")
    max_pas= pasenger_range[1]
    slider_value = [0, max_pas]
    return max_pas, slider_value


# 2nd map callback
@callback(
    Output("route_map", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
    Input('passenger-slider', 'value')
)

def update_route_map(airport_codes, year, passenger_range):
    return build_route_map(airport_codes, year, None, "PAS_BRD",passenger_range)


### RQ3 seasonality Scatterplot
@callback(
    Output("seasonality_scatter", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
)
def update_seasonality_scatter(airport_codes, year):

    # Empty airport selection = all Danish airports
    if not airport_codes:
        airport_codes = d.danish_airports

    return build_seasonality_scatter(
        d.traffic_ds,
        d.routes,
        d.airports,
        airport_codes,
        start_year=int(year),
        end_year=int(year),
        months=None,
        destinations=None,
        airport_symbols=build_airport_symbols(
            d.airports,
            d.danish_airports
        ),
    )
