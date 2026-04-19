
from django.db import models
from network.models import Device

class Connection(models.Model):
    source = models.ForeignKey(Device, related_name='source_connections', on_delete=models.CASCADE)
    target = models.ForeignKey(Device, related_name='target_connections', on_delete=models.CASCADE)
    link_type = models.CharField(max_length=50, default='ethernet')

    def __str__(self):
        return f"{self.source} → {self.target}"
