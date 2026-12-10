"""A live front panel for a power supply and a DMM, with Dash DAQ and instro."""

import atexit
from collections import deque
from datetime import datetime

import dash_daq as daq
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dcc, html
from instruments import MODE, build_instruments

# The settings that the panel starts with, and the supply's output 1 gets.
START = {"on": True, "volts": 5.0, "limit": 1.0}

psu, dmm = build_instruments()
psu.apply(
    current_limit=START["limit"],
    voltage=START["volts"],
    enable=START["on"],
    channel=1,
)
applied = dict(START)  # the settings last sent to the supply


def shutdown() -> None:
    """Turn the output off and disconnect when the app exits."""
    psu.output_enable(False, channel=1)
    psu.close()
    dmm.close()


atexit.register(shutdown)

# The last 300 samples: 2.5 minutes at one sample every 500 ms.
samples: deque[dict] = deque(maxlen=300)

# The colors of the chart and the displays. assets/panel.css has the rest of the
# look: Dash serves every file in the assets folder next to app.py.
PAPER, GRID, INK = "#efeee8", "#d4d3cb", "#1d1d1b"
ORANGE, GREEN = "#e2531f", "#3f7d4e"
LCD, LCD_INK = "#c9cdbd", "#20231d"
SANS = "Helvetica Neue, Helvetica, Arial, sans-serif"


def cell(label: str, widget, *, kind: str = "") -> html.Div:
    """One control or display on the panel, above its printed label."""
    return html.Div(
        [widget, html.Div(label, className="cap")],
        className=f"cell {kind}",
    )


def readout(component_id: str, size: int = 30) -> daq.LEDDisplay:
    """A seven-segment display, colored like an LCD."""
    return daq.LEDDisplay(
        id=component_id,
        value="0.000",
        color=LCD_INK,
        backgroundColor=LCD,
        size=size,
    )


def lamp(component_id: str, color: str) -> daq.Indicator:
    """A round lamp, lit when its value is true."""
    return daq.Indicator(id=component_id, value=False, color=color, size=14)


app = Dash(__name__)
app.title = "Bench panel"
app.layout = html.Div(
    html.Div(
        [
            html.Div(
                [
                    html.Span("bench panel", className="model"),
                    html.Span("BP 1"),
                    html.Span(f"{MODE} instruments", className="chip"),
                ],
                className="strip",
            ),
            html.Div(
                dcc.Graph(id="chart", config={"displayModeBar": False}),
                className="screen",
            ),
            html.Div(
                [
                    cell("supply / volts", readout("psu-volts")),
                    cell("supply / amps", readout("psu-amps")),
                    cell("dmm / volts dc", readout("dmm-volts")),
                ],
                className="meters",
            ),
            html.Div(
                [
                    cell(
                        "output",
                        daq.PowerButton(
                            id="output",
                            on=START["on"],
                            color=ORANGE,
                            size=56,
                        ),
                    ),
                    cell(
                        "voltage",
                        daq.Knob(
                            id="volts",
                            min=0,
                            max=12,
                            value=START["volts"],
                            scale={"start": 0, "labelInterval": 2, "interval": 1},
                            size=92,
                        ),
                        kind="dark",
                    ),
                    cell("set / volts", readout("set-volts", 20)),
                    html.Div(
                        [
                            cell("cv", lamp("cv", GREEN)),
                            cell("cc", lamp("cc", ORANGE)),
                        ],
                        className="lamps",
                    ),
                    cell(
                        "current limit",
                        daq.Knob(
                            id="limit",
                            min=0,
                            max=2,
                            value=START["limit"],
                            scale={"start": 0, "labelInterval": 5, "interval": 0.1},
                            size=92,
                        ),
                        kind="light",
                    ),
                    cell("limit / amps", readout("set-limit", 20)),
                    html.Div(className="grille"),
                ],
                className="controls",
            ),
            html.Div(
                [
                    html.Span("output 1"),
                    html.Span("sample 500 ms"),
                    html.Span(f"buffer {samples.maxlen}"),
                ],
                className="strip foot",
            ),
            dcc.Interval(id="tick", interval=500),  # milliseconds
        ],
        className="device",
    ),
    className="page",
)


@app.callback(
    Output("set-volts", "value"),
    Output("set-limit", "value"),
    Output("psu-volts", "value"),
    Output("psu-amps", "value"),
    Output("dmm-volts", "value"),
    Output("cv", "value"),
    Output("cc", "value"),
    Output("chart", "figure"),
    Input("tick", "n_intervals"),  # the interval runs the callback
    State("output", "on"),  # the controls' values come along, without running it
    State("volts", "value"),
    State("limit", "value"),
)
def update(_: int, on: bool, volts: float, limit: float) -> tuple:
    """Send the settings that changed, read both instruments, and redraw."""
    wanted = {"on": bool(on), "volts": round(volts, 1), "limit": round(limit, 2)}
    if wanted["limit"] != applied["limit"]:
        psu.set_current_limit(wanted["limit"], channel=1)
    if wanted["volts"] != applied["volts"]:
        psu.set_voltage(wanted["volts"], channel=1)
    if wanted["on"] != applied["on"]:
        psu.output_enable(wanted["on"], channel=1)
    applied.update(wanted)

    psu_volts = psu.get_voltage(channel=1).latest
    psu_amps = psu.get_current(channel=1).latest
    dmm_volts = dmm.read_dc_voltage().latest
    mode = psu.get_operating_mode(channel=1).latest  # "CV", "CC" or "OFF"
    samples.append(
        {
            "time": datetime.now(),
            "setpoint": wanted["volts"],
            "psu": psu_volts,
            "dmm": dmm_volts,
        }
    )

    times = [sample["time"] for sample in samples]
    fig = go.Figure()
    for key, name, line in [
        ("psu", "supply", {"color": INK, "width": 2}),
        ("dmm", "dmm", {"color": GREEN, "width": 2}),
        ("setpoint", "setpoint", {"color": ORANGE, "width": 1.5, "dash": "dot"}),
    ]:
        fig.add_scatter(
            x=times,
            y=[sample[key] for sample in samples],
            name=name,
            line=line,
        )
    axis = {"gridcolor": GRID, "linecolor": GRID, "zeroline": False}
    fig.update_layout(
        paper_bgcolor=PAPER,
        plot_bgcolor=PAPER,
        font={"color": "#6f6e68", "family": SANS, "size": 10},
        xaxis=axis | {"tickformat": "%H:%M:%S", "nticks": 6},
        yaxis=axis | {"range": [0, 13], "dtick": 2, "ticksuffix": " V"},
        legend={"orientation": "h", "y": 1.12, "x": 0},
        margin={"l": 44, "r": 14, "t": 30, "b": 28},
        uirevision="live",  # keep the reader's zoom and pan across updates
    )
    return (
        f"{wanted['volts']:.1f}",
        f"{wanted['limit']:.2f}",
        f"{psu_volts:.3f}",
        f"{psu_amps:.3f}",
        f"{dmm_volts:.3f}",
        mode == "CV",
        mode == "CC",
        fig,
    )


if __name__ == "__main__":
    app.run(debug=False)
