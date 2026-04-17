
from django.db import models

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

    def __str__(self):
        return f"{self.ip_address} ({self.device_type})"
        

        #Scan Model

class ScanResult(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Scan at {self.timestamp}"
