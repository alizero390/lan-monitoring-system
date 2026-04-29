from django.db import models
from django.utils import timezone


class Device(models.Model):
    DEVICE_TYPES = [
        ('router', 'Router'),
        ('switch', 'Switch'),
        ('host', 'Host'),
    ]

    ip_address = models.GenericIPAddressField(unique=True)
    mac_address = models.CharField(max_length=50, blank=True, null=True)
    hostname = models.CharField(max_length=255, blank=True, null=True)

    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES)

    status = models.CharField(max_length=20, default='offline')

    # NEW v1.1.0 Fields
    vendor = models.CharField(max_length=100, blank=True, null=True)
    ping_ms = models.FloatField(blank=True, null=True)

    first_seen = models.DateTimeField(default=timezone.now)
    last_seen = models.DateTimeField(blank=True, null=True)
    uptime_percent = models.FloatField(default=100)
    def __str__(self):
        return f"{self.ip_address} ({self.device_type})"


# OLD scan result improved
class ScanResult(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)

    total_devices = models.IntegerField(default=0)
    online_devices = models.IntegerField(default=0)
    offline_devices = models.IntegerField(default=0)

    avg_ping = models.FloatField(default=0)

    def __str__(self):
        return f"Scan at {self.timestamp}"

