import dash
import dash_bootstrap_components as dbc
import components

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], use_pages=True)
app.layout = dbc.Container(
    [
        components.header_component(),
        dash.page_container
    ],
    className="d-flex flex-column min-vh-100 p-0",
    fluid=True,
)

if __name__ == "__main__":
    app.run(debug=True)