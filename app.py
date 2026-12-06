from flask import Flask, jsonify, render_template
import subprocess

app = Flask(__name__)

def run_command(command):
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )
    return result.stdout.strip()

def get_vpn_status():
    output = run_command("nmcli -t -f DEVICE,STATE device status")

    for line in output.splitlines():
        if line.startswith("wg-ga479:connected"):
            return "online"

    return "offline"

def get_pihole_status():
    output = run_command("systemctl is-active pihole-FTL")

    if output == "active":
        return "online"

    return "offline"

def get_killswitch_status():
    output = run_command(
        "sudo nft list table inet sentinelpi_killswitch 2>/dev/null"
    )

    if 'iifname "wlan1" oifname != "wg-ga479" drop' in output:
        return "armed"

    return "offline"

def get_hotspot_status():
    output = run_command("nmcli -t -f DEVICE,STATE,CONNECTION device status")

    for line in output.splitlines():
        if line == "wlan1:connected:SentinelPi":
            return "online"

    return "offline"

def get_upstream_wifi_status():
    output = run_command("nmcli -t -f DEVICE,STATE,CONNECTION device status")

    for line in output.splitlines():
        if line.startswith("wlan0:connected:"):
            return "online"

    return "offline"

def get_uptime():
    with open("/proc/uptime", "r") as file:
        uptime_seconds = int(float(file.readline().split()[0]))

    hours = uptime_seconds // 3600
    minutes = (uptime_seconds % 3600) // 60

    return f"{hours}h {minutes}m"

def get_cpu_temp():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as file:
            temp_millidegrees = int(file.read().strip())

        temp_c = temp_millidegrees / 1000
        return f"{temp_c:.1f} C"

    except:
        return "unknown"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/status")
def status():
    return jsonify({
        "vpn": get_vpn_status(),
        "pihole": get_pihole_status(),
        "killswitch": get_killswitch_status(),
        "hotspot": get_hotspot_status(),
        "upstream_wifi": get_upstream_wifi_status(),
        "uptime": get_uptime(),
        "cpu_temp": get_cpu_temp()
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
