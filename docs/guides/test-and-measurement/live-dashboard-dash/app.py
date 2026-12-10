"""A live dashboard for a power supply and a DMM, with Plotly Dash and instro."""

import atexit
from collections import deque
from datetime import datetime

import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dcc, html
from instruments import MODE, build_instruments

START_VOLTS = 5.0

psu, dmm = build_instruments()
# Limit output 1 to 1 A, set its voltage, and turn it on.
psu.apply(current_limit=1.0, voltage=START_VOLTS, enable=True, channel=1)


def shutdown() -> None:
    """Turn the output off and disconnect when the app exits."""
    psu.output_enable(False, channel=1)
    psu.close()
    dmm.close()


atexit.register(shutdown)

# The last 300 samples: 2.5 minutes at one sample every 500 ms.
samples: deque[dict] = deque(maxlen=300)

app = Dash(__name__)
app.layout = html.Div(
    [
        html.H2("Bench dashboard"),
        html.P(f"Instruments: {MODE}"),
        html.Label("Power supply setpoint (V)"),
        dcc.Slider(
            id="setpoint",
            min=0,
            max=12,
            step=0.5,
            value=START_VOLTS,
            marks={v: str(v) for v in range(0, 13, 2)},
        ),
        dcc.Graph(id="live", style={"height": "420px"}),
        dcc.Interval(id="tick", interval=500),  # milliseconds
    ],
    style={
        "maxWidth": "960px",
        "margin": "0 auto",
        "fontFamily": "system-ui, sans-serif",
    },
)


@app.callback(
    Output("live", "figure"),
    Input("tick", "n_intervals"),  # the interval runs the callback
    State("setpoint", "value"),  # the slider's value comes along, without running it
)
def update(_: int, setpoint: float) -> go.Figure:
    """Apply the slider's setpoint, read both instruments, and redraw the chart."""
    setpoint = float(setpoint)
    last = samples[-1]["setpoint"] if samples else START_VOLTS
    if setpoint != last:
        psu.set_voltage(setpoint, channel=1)
    samples.append(
        {
            "time": datetime.now(),
            "setpoint": setpoint,
            "psu": psu.get_voltage(channel=1).latest,
            "dmm": dmm.read_dc_voltage().latest,
        }
    )

    times = [sample["time"] for sample in samples]
    fig = go.Figure()
    for key, name, line in [
        ("psu", "Power supply", {}),
        ("dmm", "DMM, 5 V rail", {}),
        ("setpoint", "Setpoint", {"dash": "dash"}),
    ]:
        fig.add_scatter(
            x=times,
            y=[sample[key] for sample in samples],
            name=name,
            line=line,
        )
    fig.update_layout(
        template="plotly_white",
        xaxis_title="Time",
        yaxis_title="Volts",
        yaxis_range=[0, 13],
        legend={"orientation": "h", "y": 1.15},
        margin={"t": 40},
        uirevision="live",  # keep the reader's zoom and pan across updates
    )
    return fig


if __name__ == "__main__":
    app.run(debug=False)
