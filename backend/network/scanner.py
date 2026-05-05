from .vendor_db import load_oui, get_vendor
import subprocess
import re
import time

from ipaddress import ip_network
from django.utils import timezone
from network.models import Device, ScanResult

# preload OUI once
load_oui()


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
        line = line.strip()

        if not line:
            continue

        match = re.search(
            r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F:-]{17})",
            line
        )

        if match:
            ip = match.group(1)
            mac = match.group(2).lower()

            if mac == "ff-ff-ff-ff-ff-ff":
                continue

            arp_entries[ip] = mac
            print(f"[ARP] {ip} → {mac}")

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

    # mark all offline first
    Device.objects.all().update(status="offline")

    # ----------------------------
    # STEP 1: Ping Scan
    # ----------------------------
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

            device.uptime_percent = min(
                100,
                round(device.uptime_percent + 0.5, 2)
            )

            device.save()
            active_devices.append(device)

            print(f"[+] Active: {ip_str}")

# 🔥 CLEAR ARP CACHE FIRST (IMPORTANT)
    subprocess.run(["arp", "-d", "*"], shell=True)
    
    # 🔥 repopulate ARP
    for device in active_devices:
     subprocess.run(["ping", "-n", "1", device.ip_address],
                   stdout=subprocess.DEVNULL)

    arp_output = get_arp_table()


    # ----------------------------
    # STEP 2: ARP + Vendor Detection
    # ----------------------------
    arp_output = get_arp_table()
    arp_entries = parse_arp_table(arp_output)

    for device in active_devices:

     mac = arp_entries.get(device.ip_address)

    # ❌ No MAC found
     if not mac:
        device.vendor = "No MAC Detected"
        device.save()

        print(f"[NO MAC] {device.ip_address}")
        continue

    # Normalize MAC
    mac = mac.lower()

    # Get vendor from OUI
    vendor = get_vendor(mac)

    # ⚠️ Handle special cases
    if vendor == "IEEE Registration Authority":
        vendor = "Private / Virtual Device"

    if not vendor or vendor == "Unknown":
        vendor = "Unknown Device"

    # ✅ Force update every scan
    device.mac_address = mac
    device.vendor = vendor

    device.save()

    print(f"[UPDATED] {device.ip_address} → {mac} ({vendor})")
    # ----------------------------
    # STEP 3: Router Detection
    # ----------------------------
    gateway_ip = get_default_gateway()

    if gateway_ip:
        Device.objects.filter(ip_address=gateway_ip).update(device_type="router")
        Device.objects.exclude(ip_address=gateway_ip).update(device_type="host")

    # ----------------------------
    # STEP 4: Offline Handling
    # ----------------------------
    offline_devices = Device.objects.filter(status="offline")

    for device in offline_devices:
        device.uptime_percent = max(
            0,
            round(device.uptime_percent - 1, 2)
        )

        device.save()

        if old_status.get(device.ip_address) == "online":
            print(f"[ALERT] {device.ip_address} went OFFLINE")

    # ----------------------------
    # STEP 5: Scan Log
    # ----------------------------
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
