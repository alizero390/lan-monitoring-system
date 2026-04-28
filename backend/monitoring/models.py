from django.db import models
from network.models import Device


class Metric(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE)

    latency = models.FloatField(null=True, blank=True)
    packet_loss = models.FloatField(null=True, blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Metrics for {self.device.ip_address}"
