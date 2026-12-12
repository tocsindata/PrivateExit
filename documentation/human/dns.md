# Choose DNS independently of the exit

For adult-domain filtering start with **cloudflare-family**. Use **opendns-family** as an alternative. Select one preset for both resolver addresses. Mixing a filtered provider with an unfiltered secondary can defeat filtering.

| --dns value | IPv4 resolvers | Intended use |
| --- | --- | --- |
| cloudflare-family | 1.1.1.3, 1.0.0.3 | Malware and adult domains |
| cloudflare-security | 1.1.1.2, 1.0.0.2 | Malware only |
| cloudflare | 1.1.1.1, 1.0.0.1 | General DNS |
| google | 8.8.8.8, 8.8.4.4 | General DNS |
| opendns-family | 208.67.222.123, 208.67.220.123 | FamilyShield adult-domain filtering |
| opendns | 208.67.222.222, 208.67.220.220 | Standard OpenDNS |
| proton | First IPv4 resolver from the imported profile | Proton routes only |

References · [Cloudflare](https://developers.cloudflare.com/1.1.1.1/ip-addresses/) · [Google](https://developers.google.com/speed/public-dns/docs/using) · [OpenDNS](https://www.opendns.com/setupguide/)

## Verify on the Windows client

Activate one tunnel, set browser Secure DNS to use the system resolver and clear stale DNS results with `ipconfig /flushdns`. Check the active tunnel with `Get-DnsClientServerAddress -AddressFamily IPv4`. Then run `nslookup example.com` to confirm ordinary resolution.

For Cloudflare Families run `nslookup nudity.testcategory.com` and `nslookup malware.testcategory.com`. These are harmless [Cloudflare test domains](https://developers.cloudflare.com/1.1.1.1/setup/). Expect a blocked answer such as 0.0.0.0 for both on the family preset. For OpenDNS visit [the resolver check](https://welcome.opendns.com/) and verify FamilyShield separately with [its test domain](https://www.exampleadultsite.com/). A resolver check alone cannot prove filtering.

The profile requests a DNS resolver. It does not enforce parental controls. Custom browser DNS, encrypted DNS in apps, cached results, direct IPs and VPN provider interception can bypass the selection. DNS cannot distinguish pages within one domain. Treat a failed test as unfiltered. Public DNS queries may travel in clear text beyond the VPN exit. The selected resolver can observe queries.

To change DNS, deactivate and edit the DNS line in the Windows profile using the complete pair above. Update any saved copy separately. On a chained gateway initially configured for public DNS, switching to private Proton DNS also requires the server firewall exception. Rebuild with the Proton preset for that change.
