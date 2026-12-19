from dash import html, register_page, callback, Input, Output, dcc
import data as d
import components as c
from analysis.RQ2 import build_route_map
from dash_bootstrap_templates import load_figure_template

load_figure_template("zephyr")
titleClassName = "fw-bold fs-3 mb-2"
register_page(__name__, path="/routes", name="Routes Map")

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
                d.danish_airports, #change to cph
                multi=True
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
                    max=1000000,
                    step=1,
                    value=[0, 1000000],
                    marks= {
                        0: '0',
                        250000: '250,000',
                        500000: '500,000',
                        750000: '750,000',
                        1000000: '1,000,000'
                    }
                ), 
                
            ], style = {"width": "800px"}),
            

        ]
    )
], className="flex-fill p-3 d-flex flex-column gap-3")

@callback(
    Output("route_map", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
    
    
    Input('passenger-slider', 'value')
)

def update_route_map(airport_codes, year, passenger_range):
    return build_route_map(airport_codes, year, None, "PAS_BRD", passenger_range)