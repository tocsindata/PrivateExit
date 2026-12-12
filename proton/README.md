# Proton directly from Windows

No AWS resources, Linux gateway or Proton desktop app required.

1. Download a dedicated [WireGuard profile from Proton](https://protonvpn.com/support/wireguard-configurations). Choose Windows and your preferred server. Save it outside the repository in a private, unsynced folder.
2. For Proton DNS, import that file directly into [WireGuard for Windows](https://www.wireguard.com/install/). No script is needed.
3. To choose a different DNS provider, use the optional converter below, then follow [Windows verification](../documentation/human/windows.md). Do not activate a second VPN at the same time.

## Optional conversion

With Python 3.10+ and a checkout of this repository, run in PowerShell from the repository root. Replace the input filename. Keep output in a private folder.

```powershell
py -3 -I privateexit.py proton --proton "$env:USERPROFILE\proton.conf" --dns cloudflare-family --output "$env:USERPROFILE\PX-Proton.conf"
```

Alternatively on Linux or macOS with Python 3.10+ use the Bash wrappers. Run as a normal user.

```bash
bash proton/install.sh --proton ~/proton.conf --dns cloudflare-family --output ~/PX-Proton.conf
```

The converter writes a new Windows profile. It accepts a single IPv4-capable peer with numeric IPv4 endpoint and IPv4 DNS first. It sets MTU 1280, keepalive 25 seconds and full-tunnel routes. It drops the IPv6 address so IPv6 is intentionally unavailable. Prefer the original profile for native dual stack. Hooks and unfamiliar fields are rejected. The output contains the same private key.

## Update

Download a fresh provider file for rotation, review project changes and pull with `git pull --ff-only`. On Windows repeat the Python command with new input and output filenames. On Bash run

```bash
bash proton/update.sh --proton ~/new-proton.conf --dns cloudflare-family --output ~/PX-New.conf
```

Deactivate the old tunnel, import and test the replacement, then remove the old profile and revoke the old key in Proton. Both wrappers generate files only. Neither updates the Windows app. See [DNS choices](../documentation/human/dns.md) and [removal](../documentation/human/operations.md).
