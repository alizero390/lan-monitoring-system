from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from network.models import Device
from topology.models import Connection
from django.shortcuts import redirect
from network.scanner import scan_network
from topology.builder import build_topology


def home(request):
    total_devices = Device.objects.count()
    routers = Device.objects.filter(device_type="router").count()
    hosts = Device.objects.filter(device_type="host").count()
    links = Connection.objects.count()

    devices = Device.objects.all()

    context = {
        "total_devices": total_devices,
        "routers": routers,
        "hosts": hosts,
        "links": links,
        "devices": devices,
    }

    return render(request, "dashboard/home.html", context)


def device_detail(request, device_id):
    device = get_object_or_404(Device, id=device_id)

    connections = Connection.objects.filter(source=device) | Connection.objects.filter(target=device)

    context = {
        "device": device,
        "connections": connections,
        "connection_count": connections.count(),
    }

    return render(request, "dashboard/device_detail.html", context)


# Discover devices
#  Update dashboard stats
# Update graph data
#  Refresh system live
def run_scan(request):
    try:
        scan_network("192.168.0.0/24")
        build_topology()

        return JsonResponse({
            "status": "success",
            "message": "Scan completed successfully"
        })

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)
        