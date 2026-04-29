from network.models import ScanResult
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from datetime import datetime
import csv
from django.http import HttpResponse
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

    online_devices = Device.objects.filter(status="online").count()
    offline_devices = Device.objects.filter(status="offline").count()

    slow_devices = Device.objects.filter(
        ping_ms__gt=100,
        status="online"
    ).count()

    devices = Device.objects.all().order_by("ip_address")

    top_slow = Device.objects.filter(
        status="online"
    ).order_by("-ping_ms")[:5]

    scan_logs = ScanResult.objects.all().order_by("-timestamp")[:10]

    chart_logs = ScanResult.objects.filter(
        avg_ping__gt=0
    ).order_by("-timestamp")[:10]

    labels = []
    online_data = []
    offline_data = []
    ping_data = []

    for log in reversed(chart_logs):
        labels.append(log.timestamp.strftime("%H:%M"))
        online_data.append(log.online_devices)
        offline_data.append(log.offline_devices)
        ping_data.append(log.avg_ping)

    uptime = 0

    if total_devices > 0:
        uptime = round((online_devices / total_devices) * 100, 1)

    context = {
        "total_devices": total_devices,
        "routers": routers,
        "hosts": hosts,
        "links": links,

        "online_devices": online_devices,
        "offline_devices": offline_devices,
        "slow_devices": slow_devices,
        "uptime": uptime,

        "devices": devices,
        "top_slow": top_slow,
        "scan_logs": scan_logs,

        "labels": labels,
        "online_data": online_data,
        "offline_data": offline_data,
        "ping_data": ping_data,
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
        
        # CSV Report
        
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="network_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'ID',
        'IP Address',
        'MAC Address',
        'Device Type',
        'Status'
    ])

    devices = Device.objects.all()

    for device in devices:
        writer.writerow([
            device.id,
            device.ip_address,
            device.mac_address,
            device.device_type,
            device.status
        ])

    return response

# Export PDF Report

def export_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="network_report.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # Title
    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, 800, "LAN Monitoring Report")

    # Date
    p.setFont("Helvetica", 10)
    p.drawString(50, 780, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Headers
    y = 750
    p.setFont("Helvetica-Bold", 11)

    p.drawString(40, y, "ID")
    p.drawString(80, y, "IP Address")
    p.drawString(180, y, "MAC Address")
    p.drawString(320, y, "Type")
    p.drawString(420, y, "Status")

    y -= 20
    p.setFont("Helvetica", 10)

    devices = Device.objects.all()

    for device in devices:
        p.drawString(40, y, str(device.id))
        p.drawString(80, y, device.ip_address)
        p.drawString(180, y, device.mac_address or "-")
        p.drawString(320, y, device.device_type)
        p.drawString(420, y, device.status)

        y -= 18

        if y < 50:
            p.showPage()
            y = 800

    p.save()
    return response
