# SentinelPi Setup Guide

These instructions document the configuration used for the SentinelPi project. Interface names, VPN profiles, and IP addresses may need adjustment on other systems.

## 1. Prerequisites

- Raspberry Pi 5 running Raspberry Pi OS Lite (64-bit)
- Two Wi-Fi interfaces: wlan0 (upstream), wlan1 (access point)
- NetworkManager
- Python 3 and python3-venv
- nftables
- Pi-hole
- A ProtonVPN account with WireGuard configuration support

## 2. Create the Wi-Fi Hotspot

The project uses NetworkManager's shared connection mode for DHCP, NAT, and IP forwarding.

```bash
sudo nmcli connection add type wifi ifname wlan1 con-name SentinelPi ssid SentinelPi

sudo nmcli connection modify SentinelPi \
  802-11-wireless.mode ap \
  802-11-wireless.band bg \
  ipv4.method shared \
  ipv4.addresses 10.42.0.1/24 \
  ipv6.method disabled \
  802-11-wireless-security.key-mgmt wpa-psk

sudo nmcli --ask connection up SentinelPi
```

Enter a strong hotspot password when prompted. Do not store passwords in the repository.

Verify using:

```bash
nmcli device status
ip route
```

## 3. Configure Pi-hole

Install Pi-hole using its official installation instructions:
https://docs.pi-hole.net/main/basic-install/

Configure Pi-hole to serve DNS requests on the hotspot interface (wlan1).

NetworkManager's dnsmasq must continue serving DHCP but stop occupying DNS port 53.

Create:

`/etc/NetworkManager/dnsmasq-shared.d/10-sentinelpi-pihole.conf`

Contents:

```ini
port=0
dhcp-option=option:dns-server,10.42.0.1
```

Restart the SentinelPi hotspot connection after applying the configuration.

Pi-hole should now handle DNS on 10.42.0.1, while NetworkManager continues providing DHCP.

Verify with:

```bash
sudo ss -lntup
sudo pihole tail
```

Pi-hole dashboard:
http://10.42.0.1/admin/

## 4. Configure ProtonVPN / WireGuard

Generate a Linux WireGuard configuration through your own ProtonVPN account.

Keep the configuration private. It contains a WireGuard private key.

Use a short interface filename, such as `wg-proton.conf`, then import it:

```bash
sudo nmcli connection import type wireguard file /path/to/wg-proton.conf
```

Replace the path with the location of your private configuration file.

NetworkManager may automatically activate the profile after importing.

Ensure the profile starts automatically:

```bash
sudo nmcli connection modify wg-proton connection.autoconnect yes
```

The actual SentinelPi installation uses the interface `wg-ga479`. Adjust references accordingly if using a different name.

Verify VPN routing using:

```bash
nmcli device status
ip rule
ip route show table all
curl https://ipinfo.io/ip
```

Check that a device connected to the SentinelPi hotspot receives the VPN public IP, not the upstream network's public IP.

## 5. VPN Kill Switch

SentinelPi uses a dedicated nftables table so that traffic forwarded from wlan1 cannot leave through a non-VPN interface.

The tested rule is:

```nft
table inet sentinelpi_killswitch {
    chain forward {
        type filter hook forward priority -10; policy accept;
        iifname "wlan1" oifname != "wg-ga479" drop
    }
}
```

Save this table to:

`/etc/nftables-sentinelpi.conf`

The main `/etc/nftables.conf` includes:

```nft
#!/usr/sbin/nft -f
include "/etc/nftables-sentinelpi.conf"
```

Do not include `flush ruleset` in this project's main nftables configuration, because NetworkManager manages its own dynamic firewall tables.

Validate and load:

```bash
sudo nft -c -f /etc/nftables.conf
sudo nft -f /etc/nftables.conf
sudo systemctl enable nftables
```

Note: If the kill-switch table already exists, loading the same table again may fail. Remove the existing temporary table before loading the saved configuration, after checking that it is safe to do so.

## 6. Install the Dashboard

Clone the repository and enter the directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The development dashboard listens on port 5000.

Open:
http://sentinelpi.local:5000/

The dashboard uses actual interface and service names from this installation. Adapt `app.py` for different interface names.

The kill-switch status check needs permission to read the nftables rules. Configure restricted read access as appropriate; do not give the web application unrestricted administrator access.

The Flask development server has no authentication and should only be used in a trusted, isolated environment. Do not expose port 5000 to the public Internet.

## 7. Verification

1. Confirm wlan0, wlan1, and WireGuard are connected.
2. Confirm Pi-hole processes DNS queries from a hotspot client.
3. Confirm the client shows the ProtonVPN public IP.
4. Disconnect WireGuard and verify the client loses Internet access.
5. Reconnect WireGuard and verify Internet access returns.
6. Reboot and verify the firewall rules remain installed.

This implementation was developed and tested as an educational security project, not a production-hardened security appliance.
