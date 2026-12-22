"""The bench's instruments: a power supply and a DMM, as instro instruments."""

import os
from collections.abc import Callable
from functools import partial

from instro import InstroDMM, InstroPSU, MeasurementFunction
from instro.drivers import SimulatedDMM, SimulatedPSU, VirtualDMM, VirtualPSU

# "virtual" needs nothing else running.
# "simulated" needs instro's two SCPI simulators.
MODE = os.getenv("INSTRO_MODE", "virtual")


SetLoad = Callable[[float], None]


def build_instruments() -> tuple[InstroPSU, InstroDMM, SetLoad | None]:
    """Connect to the power supply and the DMM, and return them open.

    The third value sets the load on the supply's output 1, in ohms. It is None
    where the panel can't set the load.
    """
    set_load: SetLoad | None = None
    if MODE == "virtual":
        # A 10 ohm load on output 1, which the panel can change.
        psu_driver = VirtualPSU(num_channels=1, load_resistance={1: 10.0})
        set_load = partial(psu_driver.set_load_resistance, channel=1)
        # The virtual instruments aren't wired together: set what the DMM measures.
        dmm_driver = VirtualDMM({MeasurementFunction.DC_VOLTAGE: 5.0})
    elif MODE == "simulated":
        # Start each simulator in its own terminal first. The power supply's
        # simulator has its own loads, which you set in its terminal.
        #   python -m instro.psu.scpi_sim_server
        #   python -m instro.dmm.scpi_sim_server --dc-voltage 5
        psu_driver = SimulatedPSU("TCPIP0::127.0.0.1::5025::SOCKET")
        dmm_driver = SimulatedDMM("TCPIP0::127.0.0.1::5026::SOCKET")
    else:
        raise ValueError(f"INSTRO_MODE must be virtual or simulated, got {MODE!r}")

    psu = InstroPSU(name="bench_psu", driver=psu_driver, num_channels=1)
    dmm = InstroDMM(name="bench_dmm", driver=dmm_driver)
    psu.open()
    dmm.open()
    return psu, dmm, set_load
