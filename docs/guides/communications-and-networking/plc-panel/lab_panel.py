# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["asyncua==2.1.0"]
# ///
"""An in-memory OPC UA server for the panel exercise. No hardware I/O."""

import asyncio

from asyncua import Server, ua


async def main() -> None:
    server = Server()
    await server.init()
    endpoint = "opc.tcp://127.0.0.1:48783/panel/"
    server.set_endpoint(endpoint)
    server.set_server_name("Learning lab panel")
    server.set_security_policy([ua.SecurityPolicyType.NoSecurity])
    server.set_identity_tokens([ua.AnonymousIdentityToken])

    ns = await server.register_namespace("urn:nominal-learning:lab-panel")
    panel = await server.nodes.objects.add_object(ns, "LabPanel")
    await panel.add_variable(ns, "SupplyVoltageV", 4.98)
    label = await panel.add_variable(ns, "RunLabel", "unassigned")
    await label.set_writable()

    async with server:
        print(f"Panel ready at {endpoint}; press Ctrl+C to stop.", flush=True)
        await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
