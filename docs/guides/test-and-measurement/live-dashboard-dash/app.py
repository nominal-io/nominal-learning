"""A live front panel for a power supply and a DMM, with Dash DAQ and instro."""

import atexit
from collections import deque
from datetime import datetime

import dash_daq as daq
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dcc, html
from instruments import MODE, build_instruments
from plotly.subplots import make_subplots

# The settings that the panel starts with.
START = {"on": True, "volts": 5.0, "limit": 1.0, "load": 10.0}

psu, dmm, set_load = build_instruments()
psu.apply(
    current_limit=START["limit"],
    voltage=START["volts"],
    enable=START["on"],
    channel=1,
)
applied = dict(START)  # the settings last sent to the instruments


def shutdown() -> None:
    """Turn the output off and disconnect when the app exits."""
    psu.output_enable(False, channel=1)
    psu.close()
    dmm.close()


atexit.register(shutdown)

# The last 120 samples: one minute at one sample every 500 ms.
samples: deque[dict] = deque(maxlen=120)

# The colors of the chart and the displays. The assets folder next to app.py has the
# rest: panel.css is the panel's look, and panel.js its sounds. Dash loads both.
CLEAR, GRID, INK = "rgba(0, 0, 0, 0)", "#d4d3cb", "#1d1d1b"
ORANGE, GREEN = "#e2531f", "#3f7d4e"
LCD, LCD_INK = "#c9cdbd", "#20231d"
SANS = "Helvetica Neue, Helvetica, Arial, sans-serif"


def cell(label: str, *parts, kind: str = "", **attributes) -> html.Div:
    """One control or display on the panel, above its printed label."""
    return html.Div(
        [*parts, html.Div(label, className="cap")],
        className=f"cell {kind}",
        **attributes,
    )


def readout(component_id: str, unit: str, size: int = 30) -> html.Div:
    """A seven-segment display, colored like an LCD, with its unit beside it."""
    display = daq.LEDDisplay(
        id=component_id,
        value="0.000",
        color=LCD_INK,
        backgroundColor=LCD,
        size=size,
    )
    return html.Div([display, html.Span(unit)], className="readout")


def knob(component_id: str, maximum: float, step: float, labels: int) -> daq.Knob:
    """A knob from 0 to ``maximum``, with a tick every ``step``."""
    return daq.Knob(
        id=component_id,
        min=0,
        max=maximum,
        value=START[component_id],
        scale={"start": 0, "interval": step, "labelInterval": labels},
        size=84,
        disabled=component_id == "load" and set_load is None,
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
                    html.Span("sound on", id="sound"),  # panel.js makes it a switch
                ],
                className="strip",
            ),
            html.Div(
                dcc.Graph(id="chart", config={"displayModeBar": False}),
                className="screen",
            ),
            html.Div(
                [
                    cell("supply", readout("psu-volts", "V")),
                    cell("supply", readout("psu-amps", "A")),
                    cell("dmm", readout("dmm-volts", "V")),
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
                        knob("volts", 12, 1, 2),
                        readout("set-volts", "V", 20),
                        kind="dark",
                    ),
                    cell(
                        "current limit",
                        knob("limit", 2, 0.1, 5),
                        readout("set-limit", "A", 20),
                        kind="light",
                    ),
                    cell(
                        "load" if set_load else "load: set in the simulator",
                        knob("load", 20, 1, 5),
                        readout("set-load", "Ω", 20),
                        kind="light",
                    ),
                    html.Div(
                        [
                            cell("off", lamp("off", INK)),
                            cell("cv", lamp("cv", GREEN)),
                            cell("cc", lamp("cc", ORANGE)),
                        ],
                        className="lamps",
                    ),
                ],
                className="controls",
            ),
            html.Div(
                [
                    html.Span("output 1"),
                    html.Span("sample 500 ms"),
                    html.Span(f"chart {samples.maxlen // 2} s"),
                ],
                className="strip foot",
            ),
            dcc.Interval(id="tick", interval=500),  # milliseconds
        ],
        className="device",
        id="panel",
    ),
    className="page",
)

# The chart's traces: a sample's key, the trace's label, its row, its line, and how
# far to move the label up, so labels of traces that meet stay apart.
TRACES = [
    ("setpoint", "setpoint", 1, {"color": ORANGE, "width": 1.5, "dash": "dot"}, 12),
    ("psu", "supply", 1, {"color": INK, "width": 2}, 0),
    ("dmm", "dmm", 1, {"color": GREEN, "width": 2}, -12),
    ("limit", "limit", 2, {"color": ORANGE, "width": 1.5, "dash": "dot"}, 8),
    ("amps", "supply", 2, {"color": INK, "width": 2}, -8),
]


def draw_chart() -> go.Figure:
    """Draw the buffer: volts above amps, each trace labeled at its newest end."""
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.64, 0.36],
        vertical_spacing=0.08,
    )
    times = [sample["time"] for sample in samples]
    for key, label, row, line, shift in TRACES:
        values = [sample[key] for sample in samples]
        fig.add_scatter(x=times, y=values, mode="lines", line=line, row=row, col=1)
        fig.add_annotation(
            x=times[-1],
            y=values[-1],
            text=label,
            font={"color": line["color"]},
            xanchor="left",
            xshift=6,
            yshift=shift,
            showarrow=False,
            row=row,
            col=1,
        )
    axis = {"gridcolor": GRID, "linecolor": GRID, "zeroline": False}
    fig.update_xaxes(axis | {"tickformat": "%H:%M:%S", "nticks": 6})
    volts = {"range": [0, 13], "dtick": 4, "ticksuffix": " V"}
    amps = {"range": [0, 2.2], "dtick": 1, "ticksuffix": " A"}
    fig.update_yaxes(axis | volts, row=1)
    fig.update_yaxes(axis | amps, row=2)
    fig.update_layout(
        paper_bgcolor=CLEAR,  # the stylesheet colors the screen behind the chart
        plot_bgcolor=CLEAR,
        font={"color": "#6f6e68", "family": SANS, "size": 10},
        template="none",  # only the settings here, not Plotly's default theme
        showlegend=False,
        margin={"l": 44, "r": 62, "t": 14, "b": 28},
        uirevision="live",  # keep the reader's zoom and pan across updates
    )
    return fig


@app.callback(Output("panel", "className"), Input("output", "on"))
def show_output(on: bool) -> str:
    """Mark the panel while the output is off, so the stylesheet can dim it."""
    return "device" if on else "device is-off"


@app.callback(
    Output("set-volts", "value"),
    Output("set-limit", "value"),
    Output("set-load", "value"),
    Output("psu-volts", "value"),
    Output("psu-amps", "value"),
    Output("dmm-volts", "value"),
    Output("off", "value"),
    Output("cv", "value"),
    Output("cc", "value"),
    Output("chart", "figure"),
    Input("tick", "n_intervals"),  # the interval runs the callback
    State("output", "on"),  # the controls' values come along, without running it
    State("volts", "value"),
    State("limit", "value"),
    State("load", "value"),
)
def update(_: int, on: bool, volts: float, limit: float, load: float) -> tuple:
    """Send the settings that changed, read both instruments, and redraw."""
    wanted = {
        "on": bool(on),
        "volts": round(volts, 1),
        "limit": round(limit, 2),
        "load": round(load, 1),
    }
    if set_load and wanted["load"] != applied["load"]:
        set_load(wanted["load"])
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
            "limit": wanted["limit"],
            "psu": psu_volts,
            "amps": psu_amps,
            "dmm": dmm_volts,
        }
    )
    return (
        f"{wanted['volts']:04.1f}",
        f"{wanted['limit']:.2f}",
        f"{wanted['load']:04.1f}",
        f"{psu_volts:06.3f}",
        f"{psu_amps:.3f}",
        f"{dmm_volts:06.3f}",
        mode == "OFF",
        mode == "CV",
        mode == "CC",
        draw_chart(),
    )


if __name__ == "__main__":
    app.run(debug=False)
