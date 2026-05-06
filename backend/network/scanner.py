from concurrent.futures import ThreadPoolExecutor, as_completed
from .vendor_db import load_oui, get_vendor

import subprocess
import re
import time

from ipaddress import ip_network
from django.utils import timezone

from network.models import Device, ScanResult


# ----------------------------
# PRELOAD OUI DATABASE
# ----------------------------
load_oui()


# ----------------------------
# Device Type Detection
# ----------------------------
def detect_device_type(vendor, mac):

    if not vendor:
        return "host"

    vendor = vendor.lower()

    # 📱 Mobile Devices
    if any(x in vendor for x in [
        "apple",
        "samsung",
        "xiaomi",
        "oppo",
        "vivo",
        "huawei"
    ]):
        return "mobile"

    # 🌐 Routers / Network Devices
    if any(x in vendor for x in [
        "cisco",
        "tenda",
        "tp-link",
        "mikrotik",
        "d-link",
        "netgear"
    ]):
        return "router"

    # 💻 Virtual Machines
    if any(x in vendor for x in [
        "vmware",
        "virtualbox",
        "microsoft"
    ]):
        return "virtual"

    # 🖥️ Default
    return "host"


# ----------------------------
# Ping Device
# ----------------------------
def ping(ip):

    start = time.time()

    try:
        result = subprocess.run(
           ["ping", "-n", "2", "-w", "1000", str(ip)],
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

            # skip broadcast MAC
            if mac == "ff-ff-ff-ff-ff-ff":
                continue

            arp_entries[ip] = mac

            print(f"[ARP] {ip} → {mac}")

    return arp_entries


# ----------------------------
# Gateway Detection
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
# Scan Single IP
# ----------------------------
def scan_ip(ip):

    online, latency = ping(ip)

    if not online:
        return None

    return {
        "ip": str(ip),
        "latency": latency
    }

# ----------------------------
# MAIN NETWORK SCAN
# ----------------------------
def scan_network(subnet):

    network = ip_network(subnet, strict=False)

    active_devices = []

    old_status = {
        d.ip_address: d.status
        for d in Device.objects.all()
    }

    # mark all devices offline first
    Device.objects.all().update(status="offline")

    # ----------------------------
    # STEP 1: Multithreaded Ping Scan
    # ----------------------------
    futures = []

    with ThreadPoolExecutor(max_workers=100) as executor:

        for ip in network.hosts():
            futures.append(
                executor.submit(scan_ip, ip)
            )

        for future in as_completed(futures):

            result = future.result()

            if not result:
                continue

            ip_str = result["ip"]
            latency = result["latency"]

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

    # ----------------------------
    # STEP 2: Clear ARP Cache
    # ----------------------------
    subprocess.run(
        ["arp", "-d", "*"],
        shell=True
    )

    # ----------------------------
    # STEP 3: Repopulate ARP Cache
    # ----------------------------
    for device in active_devices:

        subprocess.run(
            ["ping", "-n", "1", device.ip_address],
            stdout=subprocess.DEVNULL
        )

    # ----------------------------
    # STEP 4: ARP + Vendor Detection
    # ----------------------------
    arp_output = get_arp_table()

    arp_entries = parse_arp_table(arp_output)

    for device in active_devices:

        mac = arp_entries.get(device.ip_address)

        # no MAC found
        if not mac:

            device.vendor = "No MAC Detected"
            device.device_type = "unknown"

            device.save()

            print(f"[NO MAC] {device.ip_address}")

            continue

        # normalize MAC
        mac = mac.lower()

        # get vendor
        vendor = get_vendor(mac)

        # special cases
        if vendor == "IEEE Registration Authority":
            vendor = "Private / Virtual Device"

        if not vendor or vendor == "Unknown":
            vendor = "Unknown Device"

        # detect device type
        device_type = detect_device_type(vendor, mac)

        # save updates
        device.mac_address = mac
        device.vendor = vendor
        device.device_type = device_type

        device.save()

        print(
            f"[UPDATED] {device.ip_address} → "
            f"{mac} ({vendor}) [{device_type}]"
        )

    # ----------------------------
    # STEP 5: Router Detection
    # ----------------------------
    gateway_ip = get_default_gateway()

    if gateway_ip:

        Device.objects.filter(
            ip_address=gateway_ip
        ).update(device_type="router")

    # ----------------------------
    # STEP 6: Offline Handling
    # ----------------------------
    offline_devices = Device.objects.filter(status="offline")

    for device in offline_devices:

        device.uptime_percent = max(
            0,
            round(device.uptime_percent - 1, 2)
        )

        device.save()

        if old_status.get(device.ip_address) == "online":

            print(
                f"[ALERT] "
                f"{device.ip_address} went OFFLINE"
            )

    # ----------------------------
    # STEP 7: Save Scan Log
    # ----------------------------
    total = Device.objects.count()

    online = Device.objects.filter(
        status="online"
    ).count()

    offline = Device.objects.filter(
        status="offline"
    ).count()

    online_qs = Device.objects.filter(status="online")

    if online_qs.exists():

        avg_ping = round(
            sum(
                [d.ping_ms or 0 for d in online_qs]
            ) / online_qs.count(),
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