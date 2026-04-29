import subprocess
import re
import time

from ipaddress import ip_network
from django.utils import timezone

from network.models import Device, ScanResult


# ----------------------------
# Vendor Detection
# ----------------------------
def get_vendor(mac):

    if not mac:
        return "Unknown"

    prefix = mac.upper()[0:8]

    vendors = {
        "B8-27-EB": "Raspberry Pi",
        "FC-FB-FB": "Apple",
        "3C-52-82": "HP",
        "00-1B-63": "Cisco",
        "F4-5C-89": "Samsung",
        "00-50-56": "VMware",
    }

    return vendors.get(prefix, "Unknown")


# ----------------------------
# Ping Device
# ----------------------------
def ping(ip):

    start = time.time()

    try:
        result = subprocess.run(
            ["ping", "-n", "1", "-w", "500", str(ip)],
            capture_output=True,
            text=True
        )

        latency = round((time.time() - start) * 1000, 2)

        return result.returncode == 0, latency

    except Exception:
        return False, None


# ----------------------------
# ARP Table
# ----------------------------
def get_arp_table():

    result = subprocess.run(
        ["arp", "-a"],
        capture_output=True,
        text=True
    )

    return result.stdout


def parse_arp_table(output):

    arp_entries = {}

    lines = output.split("\n")

    for line in lines:

        match = re.search(
            r"(\d+\.\d+\.\d+\.\d+)\s+([\w-]+)",
            line
        )

        if match:
            ip = match.group(1)
            mac = match.group(2)

            arp_entries[ip] = mac

    return arp_entries


# ----------------------------
# Gateway
# ----------------------------
def get_default_gateway():

    result = subprocess.run(
        "ipconfig",
        capture_output=True,
        text=True
    )

    lines = result.stdout.split("\n")

    for i, line in enumerate(lines):

        if "Default Gateway" in line:

            parts = line.split(":")

            if len(parts) > 1 and parts[1].strip():
                return parts[1].strip()

            elif i + 1 < len(lines):
                next_line = lines[i + 1].strip()

                if next_line:
                    return next_line

    return None


# ----------------------------
# Main Scan
# ----------------------------
def scan_network(subnet):

    network = ip_network(subnet, strict=False)

    active_devices = []

    old_status = {
        d.ip_address: d.status
        for d in Device.objects.all()
    }

    # mark offline first
    Device.objects.all().update(status="offline")

    for ip in network.hosts():

        online, latency = ping(ip)

        if online:

            ip_str = str(ip)

            device, created = Device.objects.get_or_create(
                ip_address=ip_str,
                defaults={
                    "device_type": "host",
                    "status": "online"
                }
            )

            device.status = "online"
            device.ping_ms = latency
            device.last_seen = timezone.now()

            # uptime improve
            device.uptime_percent = min(
                100,
                round(device.uptime_percent + 0.5, 2)
            )

            device.save()

            active_devices.append(device)

            print(f"[+] Active: {ip_str}")

    # ARP MAC Detection
    arp_output = get_arp_table()
    arp_entries = parse_arp_table(arp_output)

    for device in active_devices:

        if device.ip_address in arp_entries:

            mac = arp_entries[device.ip_address]

            device.mac_address = mac
            device.vendor = get_vendor(mac)

            device.save()

    # Router Detection
    gateway_ip = get_default_gateway()

    if gateway_ip:

        Device.objects.filter(
            ip_address=gateway_ip
        ).update(device_type="router")

        Device.objects.exclude(
            ip_address=gateway_ip
        ).update(device_type="host")

    # Offline handling
    offline_devices = Device.objects.filter(status="offline")

    for device in offline_devices:

        device.uptime_percent = max(
            0,
            round(device.uptime_percent - 1, 2)
        )

        device.save()

        # alert if changed from online -> offline
        if old_status.get(device.ip_address) == "online":
            print(f"[ALERT] {device.ip_address} went OFFLINE")

    # Save Scan Log
    total = Device.objects.count()
    online = Device.objects.filter(status="online").count()
    offline = Device.objects.filter(status="offline").count()

    online_qs = Device.objects.filter(status="online")

    if online_qs.exists():
     avg_ping = round(
        sum([d.ping_ms or 0 for d in online_qs]) / online_qs.count(),
        2
    )
    else:
     avg_ping = 0

    ScanResult.objects.create(
    total_devices=total,
    online_devices=online,
    offline_devices=offline,
    avg_ping=avg_ping
)

    return active_devices
