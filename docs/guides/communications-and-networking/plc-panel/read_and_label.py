# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["instro-opcua==1.1.0"]
# ///
"""Read a simulated supply voltage and change the panel's run label."""

from instro.opcua import OpcUaClient


def checked(attribute):
    if not attribute.status.is_good:
        raise RuntimeError(attribute.status.name())
    return attribute.value


endpoint = "opc.tcp://127.0.0.1:48783/panel/"
with OpcUaClient.connect(endpoint, session_retry_limit=0) as client:
    panel = client.objects.get_child("/2:LabPanel")
    tags = {checked(node.browse_name).name: node for node in panel.children}
    print("Panel tags:", ", ".join(sorted(tags)))
    print(f"Supply: {checked(tags['SupplyVoltageV'].value)} V")

    label = tags["RunLabel"]
    if not checked(label.user_access_level).is_current_write_set:
        raise PermissionError("RunLabel is read-only for this user")
    print("Before:", checked(label.value))
    label.value = "calibration"
    observed = checked(label.value)
    if observed != "calibration":
        raise RuntimeError(f"RunLabel read back as {observed!r}")
    print("After:", observed)
