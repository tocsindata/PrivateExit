# Lightsail as your private exit

No Proton account required. Your public address is the static IPv4 assigned by AWS.

## Prepare the gateway

1. In [Lightsail](https://lightsail.aws.amazon.com/), create a fresh Ubuntu 24.04 OS-only Linux instance with public IPv4. Review [costs and transfer allowances](https://aws.amazon.com/lightsail/pricing/) first. Select a region and attach a static IPv4 in Networking. Keep it attached.
2. In the Lightsail firewall allow UDP 51820 from your client IP or required roaming range. Limit TCP 22 to your administrator IP. Remove unused inbound rules including IPv6. Keep SSH open while testing. Use a dedicated machine with no other VPN, container forwarding, active UFW or custom firewall manager.
3. Connect over SSH as ubuntu. Confirm the host key through a trusted console. Install Git and check out the project as your normal user.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/tocsindata/PrivateExit.git
cd PrivateExit
git log -1 --oneline
```

Review the checked-out scripts before running them as root. Reserve px0, pxup, table 51821, priority 10521, the inet privateexit nftables table and 10.77.0.0/24 for this gateway.

## Install

Replace the placeholder with your attached static IPv4. Cloudflare Families is the default. Substitute a [DNS preset](../documentation/human/dns.md) if desired.

```bash
sudo bash lightsail/install.sh --ip YOUR_STATIC_IPV4 --dns cloudflare-family
sudo systemctl is-active privateexit
sudo install -m 600 -o ubuntu -g ubuntu /etc/privateexit/PrivateExit.conf /home/ubuntu/PrivateExit.conf
```

From Windows PowerShell, substitute the same IP and use your SSH key with -i if necessary. Save into a private, unsynced directory.

```powershell
scp ubuntu@YOUR_STATIC_IPV4:PrivateExit.conf "$env:USERPROFILE\PrivateExit.conf"
```

After [import and verification](../documentation/human/windows.md), remove the temporary copies on the server with `rm -f ~/PrivateExit.conf`. Store any backup encrypted. The root-only client file remains on the gateway for recovery. Anyone with root access can impersonate this client.

## Update

From the same checkout after reviewing the incoming changes, run the following during a maintenance window. The tunnel briefly stops.

```bash
git pull --ff-only
sudo bash lightsail/update.sh
sudo systemctl status privateexit --no-pager
```

Keys, endpoint and DNS selection are preserved. Repeat verification. See [operations](../documentation/human/operations.md) for DNS changes, recovery, revocation and removal.
