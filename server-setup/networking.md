# Home networking: following one TCP connection

I started with a question after [setting up my home server](README.md): why can I SSH directly into another laptop on my Wi-Fi, but need a router to reach Google? I used the same Linux laptop to compare both routes and then followed a single connection in both directions.

## 1. How my laptop gets its address

On my home network, DHCP gives my laptop a temporary assignment called a **lease**. The settings include a local IP address, a subnet mask and a default gateway. A DHCP server can also supply DNS settings. A lease can be renewed, and its address can change. A reservation can help a home server keep the same address.

I checked my laptop's settings with:

```bash
ip -br address show dev wlo1
ip route show default
resolvectl status
```

My default route showed `via 192.168.1.1 dev wlo1 proto dhcp src 192.168.1.250`. My laptop's address was `192.168.1.250`; the next stop for internet traffic was `192.168.1.1`. The router was also my configured DNS server. These are observations from that session, not permanent settings.

## 2. Which device gets the packet first?

I compared the route to my server with the route to one IPv4 address returned for Google:

```bash
getent ahostsv4 google.com | awk 'NR == 1 {print $1}'
ip route get 192.168.1.149
ip route get 142.250.177.78
ip neigh show 192.168.1.1 dev wlo1
```

The server route had no `via`: my laptop could reach it directly on Wi-Fi. The Google route included `via 192.168.1.1`. Linux uses ARP to learn the MAC address of that local next hop. The packet's destination IP is still Google's.

## 3. What the socket knows

```python
import socket

with socket.create_connection(("142.250.177.78", 443), timeout=5) as s:
    print("Source:     ", s.getsockname())
    print("Destination:", s.getpeername())
```

The first run used `192.168.1.250:37384` → `142.250.177.78:443`. Linux chose a new source port in the next two runs. The script opened a TCP connection, not an HTTPS request. It showed the endpoints from my laptop's perspective, not the address Google saw.

## 4. One NAT gateway

**Network Address Translation (NAT)** changes an address in a packet. In this example the router also translates a TCP port. It saves a temporary mapping for the connection without opening a listening socket.

The public IP and translated ports below are illustrative. The router could preserve the original port if available.

```text
Laptop sends:    192.168.1.250:37384 → 142.250.177.78:443
Router sends:    203.0.113.10:51000  → 142.250.177.78:443
Google replies:  142.250.177.78:443  → 203.0.113.10:51000
Router forwards: 142.250.177.78:443  → 192.168.1.250:37384
```

The router changes the **source** on the way out and the **destination** on the way back. For the same Google IP and port, another laptop sharing the public IP would need a different public source port. The router can then use its local neighbor table to deliver the reply to the right machine.

## 5. Two NAT gateways

If my ISP also translates addresses, my router might have a shared, non-public WAN address. An ISP that shares one public IPv4 address among customers is using carrier-grade NAT (CGNAT). Here is the same connection with a second translation:

```text
Laptop sends:    192.168.1.250:37384 → 142.250.177.78:443
Home NAT:        100.64.12.34:51000  → 142.250.177.78:443
ISP NAT:         203.0.113.10:62000  → 142.250.177.78:443
Google replies:  142.250.177.78:443  → 203.0.113.10:62000
ISP reverses:    142.250.177.78:443  → 100.64.12.34:51000
Home reverses:   142.250.177.78:443  → 192.168.1.250:37384
```

Each gateway remembers only its own translation. The ISP sends the reply to my router. My router knows which laptop gets it. Google sees the ISP's public endpoint.

I have not confirmed CGNAT on my connection. To check, I can compare the router's **WAN IPv4** in its admin page with the address an external service sees, with any VPN off:

```bash
curl -4 https://api.ipify.org; echo
```

A WAN address within `100.64.0.0/10` and a different public IPv4 would be strong evidence of CGNAT. A mismatch alone does not identify who runs the extra gateway.

## 6. What the route tests showed

```bash
tracepath -n 142.250.177.78
sudo traceroute -n -T -p 443 -q 3 -w 5 142.250.177.78
```

My TCP tests reached the destination at hop 13 or 14. A star meant no reply to that probe, not a broken connection. Each probe uses a different hop limit (TTL). These tests do not show the NAT mappings or establish that my ISP uses CGNAT.

References: [NAT and ports](https://www.rfc-editor.org/rfc/rfc3022.html), [shared address space](https://www.rfc-editor.org/rfc/rfc6598.html).
