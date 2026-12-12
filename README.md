# PrivateExit
Deploy your own private VPN in your own AWS account in minutes.

## Choose your route

| Guide | Traffic path | Address sites see | Requirements |
| --- | --- | --- | --- |
| [Lightsail](lightsail/README.md) | Windows → Lightsail → internet | AWS static IP | Dedicated Ubuntu 24.04 instance |
| [Proton](proton/README.md) | Windows → Proton → internet | Proton exit | Proton WireGuard profile |
| [Lightsail with Proton](lightsail-proton/README.md) | Windows → Lightsail → Proton → internet | Proton exit | Both, with separate keys |

For a single Windows desktop start with Proton if you already have a subscription. Choose Lightsail alone for your own stable IP. Chaining adds cost and latency. Use it when the server should control the upstream route. A second hop still exposes a VPN address. None of these routes changes GPS or guarantees a particular location or streaming access.

**First release for testing.** One Windows client per gateway. The installer runs inside a fresh server you create. It changes forwarding and firewall policy for the whole host. Never run it on a shared or production machine. Use the official [WireGuard for Windows](https://www.wireguard.com/install/) toggle. Turning it off restores normal internet access.

1. Pick a route above and read its prerequisites.
2. Choose [DNS and family filtering](documentation/human/dns.md) before installing.
3. Follow the [Windows and verification guide](documentation/human/windows.md) before relying on the tunnel.
4. Keep [maintenance and removal](documentation/human/operations.md) handy.

[Documentation map](documentation/tree.md) · [History](documentation/history/history.md)
