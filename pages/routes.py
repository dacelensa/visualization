from dash import html, register_page, callback, Input, Output, dcc
import data as d
import components as c
from analysis.RQ2 import build_route_map, MEASURE_LABELS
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
