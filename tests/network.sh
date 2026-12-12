#!/bin/bash
# Run as root on a disposable Linux runner. No cloud or provider credentials.
set -euo pipefail
cd "$(dirname "$0")/.."
ns=px-test-$$
trap 'for n in gateway client wan proton; do ip netns del "$ns-$n" || true; done' EXIT
for n in gateway client wan proton; do ip netns add "$ns-$n"; done
gw() { ip netns exec "$ns-gateway" "$@"; }
pair() {
    ip -n "$ns-gateway" link add "$1" type veth peer name peer netns "$ns-$2"
    ip -n "$ns-gateway" address add "$3.1/24" dev "$1"
    ip -n "$ns-gateway" link set "$1" up
    ip -n "$ns-$2" address add "$3.2/24" dev peer
    ip -n "$ns-$2" link set peer up
    ip -n "$ns-$2" route add default via "$3.1"
}
pair px0 client 10.77.0
pair eth0 wan 192.0.2
pair pxup proton 198.51.100
for n in wan proton; do
    ip -n "$ns-$n" address add 203.0.113.5/32 dev lo
    ip -n "$ns-$n" link set lo up
done
gw sysctl -w net.ipv4.ip_forward=1 net.ipv4.conf.pxup.rp_filter=2
gw ip route add default via 192.0.2.2
gw ip route add default via 198.51.100.2 table 51821
gw ip rule add priority 10521 iif px0 lookup 51821
rules() { python3 -c 'import privateexit,sys; print(privateexit.firewall(sys.argv[1]))' "$1" | gw nft -f -; }
probe() { ip netns exec "$ns-client" ping -c 1 -W 2 203.0.113.5; }
rules pxup
probe
gw ip link del pxup
if probe; then echo "Unexpected fallback to WAN"; exit 1; fi
gw nft delete table inet privateexit
rules eth0
probe
