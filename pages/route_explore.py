from dash import html, register_page

register_page(__name__, path="/route-explore", name="route_explore")
layout = html.H1("Route exploration")
