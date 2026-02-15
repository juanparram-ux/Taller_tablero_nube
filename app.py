import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import plotly.graph_objs as go
import numpy as np
import pandas as pd
import datetime as dt


app = dash.Dash(
    __name__,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
app.title = "Dashboard energía"

server = app.server
app.config.suppress_callback_exceptions = True


# Load data from csv
def load_data():
    # To do: Completar la función
    pass


# Cargar datos
data = load_data()


# Graficar serie
def plot_series(data, initial_date, proy):
    data_plot = data.loc[initial_date:]
    data_plot = data_plot[:-(120-proy)]

    fig = go.Figure([
        go.Scatter(
            name='Demanda energética',
            x=data_plot.index,
            y=data_plot['AT_load_actual_entsoe_transparency'],
            mode='lines',
            line=dict(color="#188463"),
        ),
        go.Scatter(
            name='Proyección',
            x=data_plot.index,
            y=data_plot['forecast'],
            mode='lines',
            line=dict(color="#bbffeb"),
        ),
        go.Scatter(
            name='Upper Bound',
            x=data_plot.index,
            y=data_plot['Upper bound'],
            mode='lines',
            marker=dict(color="#444"),
            line=dict(width=0),
            showlegend=False
        ),
        go.Scatter(
            name='Lower Bound',
            x=data_plot.index,
            y=data_plot['Lower bound'],
            marker=dict(color="#444"),
            line=dict(width=0),
            mode='lines',
            fillcolor="rgba(242, 255, 251, 0.3)",
            fill='tonexty',
            showlegend=False
        )
    ])

    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        yaxis_title='Demanda total [MW]',
        hovermode="x"
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color="#2cfec1"
    )

    fig.update_xaxes(showgrid=True, gridwidth=0.25, gridcolor='#7C7C7C')
    fig.update_yaxes(showgrid=True, gridwidth=0.25, gridcolor='#7C7C7C')

    return fig


def description_card():
    return html.Div(
        id="description-card",
        children=[
            html.H3("Pronóstico de producción energética"),
            html.Div(
                id="intro",
                children=(
                    "Esta herramienta contiene información sobre la demanda "
                    "energética total en Austria cada hora según lo publicado "
                    "en ENTSO-E Data Portal. Adicionalmente, permite realizar "
                    "pronósticos hasta 5 días en el futuro."
                )
            ),
        ],
    )


def generate_control_card():
    return html.Div(
        id="control-card",
        children=[

            html.P("Seleccionar fecha y hora inicial:"),

            html.Div(
                id="componentes-fecha-inicial",
                children=[
                    html.Div(
                        id="componente-fecha",
                        children=[
                            dcc.DatePickerSingle(
                                id='datepicker-inicial',
                                min_date_allowed=min(data.index.date),
                                max_date_allowed=max(data.index.date),
                                initial_visible_month=min(data.index.date),
                                date=max(data.index.date)-dt.timedelta(days=7)
                            )
                        ],
                        style=dict(width='30%')
                    ),

                    html.P(" ", style=dict(width='5%', textAlign='center')),

                    html.Div(
                        id="componente-hora",
                        children=[
                            dcc.Dropdown(
                                id="dropdown-hora-inicial-hora",
                                options=[{"label": i, "value": i} for i in np.arange(0,25)],
                                value=pd.to_datetime(
                                    max(data.index)-dt.timedelta(days=7)
                                ).hour,
                            )
                        ],
                        style=dict(width='20%')
                    ),
                ],
                style=dict(display='flex')
            ),

            html.Br(),

            html.Div(
                id="campo-slider",
                children=[
                    html.P("Ingrese horas a proyectar:"),
                    dcc.Slider(
                        id="slider-proyeccion",
                        min=0,
                        max=119,
                        step=1,
                        value=0,
                        marks=None,
                        tooltip={"placement": "bottom", "always_visible": True},
                    )
                ]
            )
        ]
    )


app.layout = html.Div(
    id="app-container",
    children=[

        html.Div(
            id="left-column",
            className="four columns",
            children=[description_card(), generate_control_card()]
            + [
                html.Div(
                    ["initial child"],
                    id="output-clientside",
                    style={"display": "none"}
                )
            ],
        ),

        html.Div(
            id="right-column",
            className="eight columns",
            children=[
                html.Div(
                    id="model_graph",
                    children=[
                        html.B("Demanda energética total en Austria [MW]"),
                        html.Hr(),
                        dcc.Graph(id="plot_series")
                    ],
                ),
            ],
        ),
    ],
)


@app.callback(
    Output(component_id="plot_series", component_property="figure"),
    [
        Input(component_id="datepicker-inicial", component_property="date"),
        Input(component_id="dropdown-hora-inicial-hora", component_property="value"),
        Input(component_id="slider-proyeccion", component_property="value")
    ]
)
def update_output_div(date, hour, proy):

    if ((date is not None) & (hour is not None) & (proy is not None)):
        hour = str(hour)
        minute = str(0)

        initial_date = date + " " + hour + ":" + minute
        initial_date = pd.to_datetime(initial_date, format="%Y-%m-%d %H:%M")

        plot = plot_series(data, initial_date, int(proy))
        return plot


if __name__ == "__main__":
    app.run_server(debug=True)
