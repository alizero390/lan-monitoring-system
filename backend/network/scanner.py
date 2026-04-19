import subprocess
import re
from ipaddress import ip_network
from .models import Device
from network.models import Device


def ping(ip):
    """
    Ping a single IP address
    """
    try:
        result = subprocess.run(
            ["ping", "-n", "1", "-w", "500", str(ip)],
            stdout=subprocess.DEVNULL
        )
        return result.returncode == 0
    except Exception:
        return False


def get_arp_table():
    """
    Get ARP table from system
    """
    result = subprocess.run(["arp", "-a"], capture_output=True, text=True)
    return result.stdout


def parse_arp_table(arp_output):
    """
    Extract IP and MAC from ARP table
    """
    arp_entries = {}

    lines = arp_output.split("\n")

    for line in lines:
        match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([\w-]+)\s+", line)
        if match:
            ip = match.group(1)
            mac = match.group(2)
            arp_entries[ip] = mac

    return arp_entries
def get_default_gateway():
    """
    Get default gateway (router IP) on Windows
    """
    result = subprocess.run("ipconfig", capture_output=True, text=True)

    lines = result.stdout.split("\n")

    for i, line in enumerate(lines):
        if "Default Gateway" in line:
            parts = line.split(":")
            # Case 1: Gateway on same line
            if len(parts) > 1 and parts[1].strip():
                return parts[1].strip()
            # Case 2: Gateway on next line
            elif i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if next_line:
                    return next_line

    return None





def scan_network(subnet):
    """
    Scan network and collect devices + MAC addresses
    """
    network = ip_network(subnet, strict=False)

    active_devices = []

    # Step 1: Ping scan
    for ip in network.hosts():
        if ping(ip):
            print(f"[+] Active: {ip}")

            device, created = Device.objects.get_or_create(
                ip_address=str(ip),
                defaults={
                    # "device_type": "host",
                    "status": "online"
                }
            )

            if not created:
                device.status = "online"
                device.save()

            active_devices.append(device)

    # Step 2: Get ARP table
    arp_output = get_arp_table()
    arp_entries = parse_arp_table(arp_output)

    # Step 3: Assign MAC addresses
    for device in active_devices:
        ip = device.ip_address
        if ip in arp_entries:
            device.mac_address = arp_entries[ip]
            device.save()
            
              # Step 4: Device Type Detection
    gateway_ip = get_default_gateway()
    print("Gateway:", gateway_ip)

# Set router
    Device.objects.filter(ip_address=gateway_ip).update(device_type="router")

# Set all others as host
    Device.objects.exclude(ip_address=gateway_ip).update(device_type="host")


    return active_devices
