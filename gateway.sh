#!/bin/bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")" && pwd)
mode=$1
action=$2
shift 2
if [[ $EUID != 0 ]]; then echo "Run with sudo on a dedicated Ubuntu 24.04 host." >&2; exit 1; fi
source /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || { echo "Requires Ubuntu 24.04"; exit 1; }
if [[ $action == install ]]; then
    [[ ! -e /etc/privateexit ]] || { echo "Already initialized. See recovery guide."; exit 1; }
    apt-get update
    apt-get install -y wireguard-tools nftables python3 iproute2 procps
    for dev in px0 pxup; do
        if ip link show "$dev" &>/dev/null; then echo "Interface in use"; exit 1; fi
    done
    if nft list table inet privateexit &>/dev/null || ip rule show | grep -q '^10521:'; then
        echo "Routing or firewall conflict"; exit 1
    fi
    exec python3 -I "$root/privateexit.py" "$mode" "$@"
fi
exec python3 -I "$root/privateexit.py" "$mode" --update "$@"
