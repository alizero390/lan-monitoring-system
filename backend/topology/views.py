from django.shortcuts import render
from network.models import Device
from .models import Connection

# What This Does
# Converts DB → JSON-like structure
# Sends to frontend
def topology_view(request):
    devices = Device.objects.all()
    connections = Connection.objects.all()

    nodes = []
    edges = []

    # Nodes
    for device in devices:
        nodes.append({
            "id": device.id,
            "label": f"{device.ip_address}",
            "group": device.device_type
        })

    # Edges
    for conn in connections:
        edges.append({
            "from": conn.source.id,
            "to": conn.target.id
        })

    context = {
        "nodes": nodes,
        "edges": edges
    }

    return render(request, "topology/topology.html", context)

