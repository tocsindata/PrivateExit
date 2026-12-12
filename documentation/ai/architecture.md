# Maintenance notes

The three install/update pairs delegate to privateexit.py. Only gateway paths use gateway.sh and privateexit.service. Preserve the single-client invariant. The gateway generates both client and server keys locally. Proton input is parsed as data and reconstructed with an allowlist. Never log secrets or load arbitrary hooks.

px0 receives the client. A dedicated nftables forward chain drops by default, blocks private and metadata destinations and accepts only the selected egress. The optional Proton resolver exception is limited to pxup on port 53. An incoming-interface policy rule selects table 51821 for chained traffic. Losing this route must never authorize direct WAN forwarding. Host management stays on the main table. The server is dedicated because forwarding policy applies globally.

Run `python3 -m unittest -v` with synthetic keys. On a disposable Ubuntu 24.04 runner install nftables, iproute2 and iputils-ping and run `sudo bash tests/network.sh`. This uses veth pairs and network namespaces to exercise the selected egress, route loss and direct control. It does not exercise real WireGuard handshakes, systemd or provider behavior. Repeat manual Windows and gateway checks after changes.
