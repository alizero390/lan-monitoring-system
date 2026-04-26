from django.urls import path
from .views import home, device_detail, run_scan, export_csv
urlpatterns = [
    path("", home, name="home"),
    path("device/<int:device_id>/", device_detail, name="device_detail"),
    path("scan/", run_scan, name="run_scan"),
    path("export/csv/", export_csv, name="export_csv"),
]
