"""PrivateExit: generate Windows profiles and manage a dedicated Ubuntu gateway."""
import argparse
import base64
import configparser
import ipaddress
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path("/etc/privateexit")
SERVICE = "privateexit.service"
DNS = {
    "cloudflare-family": "1.1.1.3, 1.0.0.3",
    "cloudflare-security": "1.1.1.2, 1.0.0.2",
    "cloudflare": "1.1.1.1, 1.0.0.1",
    "google": "8.8.8.8, 8.8.4.4",
    "opendns-family": "208.67.222.123, 208.67.220.123",
    "opendns": "208.67.222.222, 208.67.220.220",
    "proton": None,
}


def run(*args, data=None, check=True):
    return subprocess.run(args, input=data, text=True, stdout=subprocess.PIPE,
                          check=check).stdout.strip()


def key(value):
    if len(base64.b64decode(value, validate=True)) != 32:
        raise ValueError("Invalid WireGuard key")
    return value


def public_ip(s):
    ip = ipaddress.IPv4Address(s)
    if not ip.is_global or ip.is_multicast:
        raise ValueError("Expected public IPv4 address")
    return str(ip)


def proton(path):
    # Reconstruct a small allowlist. Never execute imported wg-quick hooks.
    c = configparser.ConfigParser(interpolation=None)
    with Path(path).open(encoding="utf-8-sig") as f:
        c.read_file(f)
    i, p = c["Interface"], c["Peer"]
    if set(c.sections()) != {"Interface", "Peer"} or c.defaults() or \
            set(i) - {"privatekey", "address", "dns", "mtu"} or \
            set(p) - {"publickey", "endpoint", "allowedips", "persistentkeepalive"}:
        raise ValueError("Unsupported profile fields")
    if "0.0.0.0/0" not in p["AllowedIPs"].replace(" ", "").split(","):
        raise ValueError("Download a full-tunnel Proton profile")
    host, port = p["Endpoint"].rsplit(":", 1)
    if not 1 <= int(port) <= 65535:
        raise ValueError("Invalid port")
    addresses = (ipaddress.ip_interface(x.strip()) for x in i["Address"].split(","))
    addr = next((str(a) for a in addresses if a.version == 4), None)
    if not addr:
        raise ValueError("IPv4 tunnel address required")
    return dict(private=key(i["PrivateKey"]), public=key(p["PublicKey"]),
                address=addr, endpoint=f"{public_ip(host)}:{int(port)}",
                dns=str(ipaddress.IPv4Address(i["DNS"].split(",")[0].strip())))


def config(private, public, endpoint=None, address=None, dns=None):
    lines = ["[Interface]", "PrivateKey = " + private]
    if address:
        lines += ["Address = " + address, "DNS = " + dns, "MTU = 1280"]
    if not endpoint:
        lines.append("ListenPort = 51820")
    lines += ["", "[Peer]", "PublicKey = " + public]
    if endpoint:
        lines += ["Endpoint = " + endpoint, "PersistentKeepalive = 25",
                  "AllowedIPs = 0.0.0.0/0" + (", ::/0" if address else "")]
    else:
        lines.append("AllowedIPs = 10.77.0.2/32")
    return "\n".join(lines) + "\n"


def save(path, content):
    with path.open("x", encoding="utf8", newline="\n") as f:
        f.write(content)


def provision(a):
    up = proton(a.proton) if a.mode != "lightsail" else None
    dns = DNS[a.dns] or (up and up["dns"])
    if not dns:
        raise ValueError("Proton DNS requires a Proton route")
    if a.mode == "proton":
        save(a.output, config(up["private"], up["public"], up["endpoint"],
                              up["address"], dns))
        print("Import", a.output, "into WireGuard for Windows")
        return
    if a.output != Path("PrivateExit.conf") or (a.mode == "lightsail" and a.proton):
        raise ValueError("Unexpected option for this gateway")
    endpoint = public_ip(a.ip) + ":51820"
    ROOT.mkdir(mode=0o700)
    server, client = run("wg", "genkey"), run("wg", "genkey")
    save(ROOT / "down.conf", config(server, run("wg", "pubkey", data=client + "\n")))
    if up:
        save(ROOT / "up.conf", config(up["private"], up["public"], up["endpoint"]))
    save(ROOT / "settings.json", json.dumps(
        dict(mode=a.mode, address=up and up["address"], dns=a.dns, resolver=dns)))
    save(ROOT / "PrivateExit.conf", config(client, run("wg", "pubkey", data=server + "\n"),
                                            endpoint, "10.77.0.2/32", dns))
    deploy(a.mode)


def deploy(mode):
    if json.loads((ROOT / "settings.json").read_text())["mode"] != mode:
        raise ValueError("Use the updater for the installed route")
    src = Path(__file__).resolve().parent
    for name, dest in [("privateexit.py", "/usr/local/sbin/privateexit.py"),
                       (SERVICE, "/etc/systemd/system/" + SERVICE)]:
        run("install", "-m", "644", str(src / name), dest)
    run("systemctl", "daemon-reload")
    run("systemctl", "enable", SERVICE)
    run("systemctl", "restart", SERVICE)
    print("Gateway restarted. Windows profile: /etc/privateexit/PrivateExit.conf")


def firewall(dev):
    if not dev or any(x not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-" for x in dev):
        raise ValueError("Invalid network interface")
    return f"""table inet privateexit {{
 chain input {{
  type filter hook input priority -10; policy accept;
  iifname "px0" drop
  iifname "pxup" drop
 }}
 chain forward {{
  type filter hook forward priority -10; policy drop;
  iifname "px0" ip daddr {{ 0.0.0.0/8, 10.0.0.0/8, 100.64.0.0/10, 127.0.0.0/8, 169.254.0.0/16, 172.16.0.0/12, 192.168.0.0/16, 224.0.0.0/4 }} drop
  iifname "px0" ip saddr 10.77.0.2 oifname "{dev}" accept
  iifname "{dev}" oifname "px0" ct state established,related accept
 }}
 chain nat {{
  type nat hook postrouting priority srcnat; policy accept;
  ip saddr 10.77.0.2 oifname "{dev}" masquerade
 }}
}}
"""


def link(dev, filename, address, mtu):
    run("ip", "link", "add", dev, "type", "wireguard")
    run("wg", "setconf", dev, str(ROOT / filename))
    run("ip", "addr", "add", address, "dev", dev)
    run("ip", "link", "set", dev, "mtu", mtu, "up")


def start():
    settings = json.loads((ROOT / "settings.json").read_text())
    chained = settings["mode"] == "lightsail-proton"
    dev = "pxup" if chained else json.loads(run("ip", "-j", "route", "get", "1.1.1.1"))[0]["dev"]
    rules = firewall(dev)
    if chained and settings["dns"] == "proton":
        resolver = str(ipaddress.IPv4Address(settings["resolver"]))
        rules = rules.replace('  iifname "px0" ip daddr {',
                              f'  iifname "px0" oifname "pxup" ip daddr {resolver} meta l4proto {{ tcp, udp }} th dport 53 accept\n  iifname "px0" ip daddr {{')
    run("nft", "-f", "-", data=rules)
    state = Path("/run/privateexit-forward")
    if not state.exists():
        save(state, run("sysctl", "-n", "net.ipv4.ip_forward"))
    run("sysctl", "-w", "net.ipv4.ip_forward=1")
    if chained:
        link("pxup", "up.conf", settings["address"], "1360")
        run("sysctl", "-w", "net.ipv4.conf.pxup.rp_filter=2")
        run("ip", "route", "add", "default", "dev", "pxup", "table", "51821")
    link("px0", "down.conf", "10.77.0.1/24", "1280")
    if chained:
        run("ip", "rule", "add", "priority", "10521", "iif", "px0", "lookup", "51821")


def stop():
    run("ip", "rule", "del", "priority", "10521", "iif", "px0", "lookup", "51821", check=False)
    for dev in ["px0", "pxup"]:
        if Path("/sys/class/net", dev).exists():
            run("ip", "link", "del", dev)
    state = Path("/run/privateexit-forward")
    if state.exists():
        run("sysctl", "-w", "net.ipv4.ip_forward=" + state.read_text())
        state.unlink()
    run("nft", "delete", "table", "inet", "privateexit", check=False)


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1:] == ["start"]:
        start()
    elif sys.argv[1:] == ["stop"]:
        stop()
    else:
        parser = argparse.ArgumentParser()
        parser.add_argument("mode", choices=["lightsail", "lightsail-proton", "proton"])
        parser.add_argument("--ip")
        parser.add_argument("--proton", type=Path)
        parser.add_argument("--dns", choices=DNS)
        parser.add_argument("--output", type=Path, default=Path("PrivateExit.conf"))
        parser.add_argument("--update", action="store_true")
        args = parser.parse_args()
        if args.update and args.mode != "proton":
            if args.proton or args.ip or args.dns or args.output != Path("PrivateExit.conf"):
                parser.error("Gateway updates preserve settings and accept no options")
            deploy(args.mode)
        else:
            if args.mode != "proton" and not args.ip:
                parser.error("Provide --ip STATIC_PUBLIC_IPV4")
            if args.mode != "lightsail" and not args.proton:
                parser.error("Provide --proton PATH")
            args.dns = args.dns or ("cloudflare-family" if args.mode == "lightsail" else "proton")
            provision(args)
