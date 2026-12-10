"""The bench's instruments: a power supply and a DMM, as instro instruments."""

import os

from instro import InstroDMM, InstroPSU, MeasurementFunction
from instro.drivers import SimulatedDMM, SimulatedPSU, VirtualDMM, VirtualPSU

# "virtual" needs nothing else running.
# "simulated" needs instro's two SCPI simulators.
MODE = os.getenv("INSTRO_MODE", "virtual")


def build_instruments() -> tuple[InstroPSU, InstroDMM]:
    """Connect to the power supply and the DMM, and return them open."""
    if MODE == "virtual":
        # A 10 ohm load on output 1.
        psu_driver = VirtualPSU(num_channels=1, load_resistance={1: 10.0})
        # The virtual instruments aren't wired together: set what the DMM measures.
        dmm_driver = VirtualDMM({MeasurementFunction.DC_VOLTAGE: 5.0})
    elif MODE == "simulated":
        # Start each simulator in its own terminal first:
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
    return psu, dmm
