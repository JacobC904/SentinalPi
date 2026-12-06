
# SentinelPi

SentinelPi is a Raspberry Pi 5-based security gateway that creates a private Wi-Fi network for connected devices. It combines DNS filtering, VPN routing, a VPN kill switch, and a custom web dashboard into one system.

The goal is to provide these protections through the Raspberry Pi rather than requiring each connected device to be configured individually.

## Features

- **Private Wi-Fi Hotspot:** Creates a wireless network called SentinelPi.
- **DNS Filtering:** Uses Pi-hole to block requests to unwanted domains.
- **VPN Routing:** Routes connected devices' Internet traffic through ProtonVPN using WireGuard.
- **VPN Kill Switch:** Blocks hotspot clients from accessing the Internet outside the VPN tunnel.
- **Web Dashboard:** Displays live security and system status using Python, Flask, HTML, CSS, and JavaScript.
- **Protection Visualization:** Displays an animated ASCII-style representation of the network's protection path.

## Hardware

- Raspberry Pi 5 (8 GB RAM)
- Raspberry Pi power supply
- microSD card
- USB Wi-Fi adapter supporting access point mode
- Phone or laptop for testing

## Software

- Raspberry Pi OS Lite (64-bit)
- NetworkManager
- Pi-hole
- ProtonVPN (WireGuard configuration)
- nftables
- Python 3
- Flask

## Network Architecture

```text
              Upstream Wi-Fi / Internet
                         |
                      wlan0
                         |
                   Raspberry Pi 5
                     SentinelPi
                         |
               +---------+---------+
               |                   |
          Pi-hole DNS          WireGuard VPN
           Filtering           ProtonVPN
               |                   |
               +---------+---------+
                         |
                 Firewall / Kill Switch
                         |
                       wlan1
                         |
                 SentinelPi Hotspot
                         |
                   Phone / Laptop
```

This is a simplified component diagram. DNS requests are handled by Pi-hole, while Internet traffic is routed through WireGuard. The kill switch restricts forwarded hotspot traffic to the VPN interface.

## Dashboard

The SentinelPi dashboard provides automatically refreshed information about:

- ProtonVPN connection status
- Pi-hole service status
- VPN kill-switch configuration
- SentinelPi hotspot status
- Upstream Wi-Fi connection
- System uptime
- CPU temperature

The dashboard uses an ASCII-inspired security terminal design and updates approximately every three seconds.

## Installation and Setup

See [SETUP.md](SETUP.md) for the installation and configuration guide.

The guide covers the Wi-Fi hotspot, Pi-hole DNS filtering, ProtonVPN/WireGuard, persistent VPN kill switch, dashboard installation, and verification tests.

A personal ProtonVPN WireGuard configuration is required and is not included in this repository for security reasons.

## Security Considerations

- WireGuard private keys and VPN configuration files must never be committed to this repository.
- The dashboard is intended for use on a trusted local network.
- The dashboard does not currently provide authentication.
- A VPN improves traffic privacy but does not guarantee anonymity.
- Pi-hole filters domains at the DNS level and cannot block every advertisement or malicious request.

## Project Status

The core security gateway, DNS filtering, VPN routing, persistent kill switch, and live dashboard have been implemented and tested.

Connected-device analytics and live traffic graphs are outside the final project scope.
