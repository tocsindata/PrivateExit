# Windows on and off

1. Install [WireGuard](https://www.wireguard.com/install/). Keep configuration files out of Git, email, chat, logs and synced folders. Use a short unique name such as PX-AWS.conf or PX-Proton.conf.
2. Choose **Import tunnel(s) from file**. Select the appropriate file. Do not share profile screenshots. Protect or delete the original after import.
3. Check that the single peer covers 0.0.0.0/0 and ::/0 and that **Block untunneled traffic** is checked. This can block LAN printers and shares. See [Windows routing behavior](https://git.zx2c4.com/wireguard-windows/about/docs/netquirk.md).
4. Click **Activate**. Generate traffic and check for a recent handshake and increasing receive counters. The tray menu toggles saved tunnels. Use one at a time. **Deactivate** restores ordinary routing. Close sensitive apps before switching or disconnecting.

## Acceptance checks

Record the normal public IP privately before activation. Check again using [IPLeak](https://ipleak.net/) and [BrowserLeaks WebRTC](https://browserleaks.com/webrtc). Expect the attached AWS IP on Lightsail alone or a Proton address on either Proton route. A private LAN address is different from an exposed public ISP IP. Generated profiles are IPv4-only inside the tunnel. Check that `curl.exe -6 https://api64.ipify.org` fails for these profiles. An original dual-stack Proton profile may show a provider IPv6 address. Stop if you see your ISP address.

Run the [DNS checks](dns.md). On a disposable gateway use a separate administrative connection to stop privateexit while leaving Windows connected. New internet requests should fail. Restart the service and confirm recovery. For chained mode also test bringing pxup down from the server console and verify the client cannot browse via AWS. Restart privateexit to recover. Test after reboot and sleep.

Windows location services, browser permissions, cookies and signed-in account history are independent. Disable location access separately if appropriate. Manual disconnection, startup before activation and a stopped WireGuard service are outside the tunnel's protection.
