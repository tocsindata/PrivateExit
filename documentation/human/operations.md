# Maintenance and removal

Use a separate administrative connection. Avoid changing routes over the tunnel being serviced. The gateway scripts require a trusted checkout. The updater reinstalls the reviewed local Python program and systemd unit and restarts the service. It preserves files in /etc/privateexit and does not pull from Git, upgrade Ubuntu or rotate keys. Patch Ubuntu and WireGuard separately. Back up configuration in encrypted storage and record the working commit before changes.

## Diagnose

- Check `sudo systemctl status privateexit --no-pager`, `sudo journalctl -u privateexit -n 30`, `sudo wg show`, `ip rule show` and `sudo nft list table inet privateexit`. Keep logs private. Never post a configuration dump.
- No handshake usually means a blocked UDP port, changed public address, incorrect keys or a stopped service. Check the Lightsail firewall and host firewall separately.
- For chained mode send traffic first. Verify both handshakes and `ip route show table 51821`. Missing upstream connectivity should stop forwarding. A green Windows icon alone cannot verify this.
- For a bad update check out the previous reviewed commit and run the same route's update.sh. For an interrupted installation with complete settings and peer files, retry update.sh. If files are incomplete, rebuild a fresh instance. The installer refuses to overwrite existing keys.
- To revoke the only client immediately stop and disable the service and close UDP 51820. Rebuild with new keys before reconnecting. Revoke a compromised Proton profile through Proton as well.

## Remove

Deactivate and remove the Windows tunnel. Remove exported copies from private storage when no longer needed. For direct Proton, revoke the corresponding provider key. For either AWS route run `sudo systemctl disable --now privateexit` and confirm px0, pxup and the privateexit nftables table are gone. The service restores the saved IPv4 forwarding flag on clean stop. For a chained gateway also revoke the upstream key.

Delete the dedicated instance in Lightsail, release its static IP and review snapshots, attached storage and billing separately. Stopping the service does not stop AWS charges. Snapshots can contain private keys.
