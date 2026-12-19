from dash import html, register_page, callback, Input, Output, dcc
import data as d
import components as c
from analysis.RQ2 import build_route_map, MEASURE_LABELS
from dash_bootstrap_templates import load_figure_template


load_figure_template("zephyr")

titleClassName = "fw-bold fs-3 mb-2"

register_page(__name__, path="/routes", name="Routes")

layout = html.Div([
    c.section_component(
        "route_map_section",
        "Passenger traffic routes",

        content=html.Div([
            html.Label("Passenger volume",style={"margin-top": "10px", "margin-bottom": "10px"}),
        
            
            dcc.RangeSlider(
                id='passenger-slider',
                min=0,
                max=100000,
                step=1,
                value=[0, 100000],
                marks= {
                    0: '0',
                    25000: '25,000',
                    50000: '50,000',
                    75000: '75,000',
                    100000: '100,000'
                }
             ),
             
             dcc.Graph(id="route_map"),
             
        ]),
    


        filters=[
            c.filter_component(
                "airport-filter", 
                "Airport", 
                d.danish_airports_filter_options,
                d.danish_airports,
                multi=True
            ),
            c.filter_component(
                "year-filter", 
                "Year", 
                d.year_filter_options,
                d.year_filter_options[-1]
            ),
            c.filter_component(
                "month-filter", 
                "Month", 
                d.month_filter_options,
                1
            ),
            c.filter_component(
                "measure-filter", 
                "Measure", 
                MEASURE_LABELS,
                "PAS_BRD"
            ),

        ]
    )
], className="flex-fill p-3 d-flex flex-column gap-3")

@callback(
    Output("route_map", "figure"),
    Input("airport-filter", "value"),
    Input("year-filter", "value"),
    Input("month-filter", "value"),
    Input("measure-filter", "value"),
    Input('passenger-slider', 'value')
)

def update_route_map(airport_codes, year, month, measure, passenger_range):
    return build_route_map(airport_codes, year, month, measure, passenger_range)