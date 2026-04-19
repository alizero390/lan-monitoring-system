from network.models import Device
from .models import Connection


# What This Does
# Finds router
# Connects it to all devices
# Stores edges in DB


def build_topology():
    """
    Create connections between devices
    """

    # Clear old connections
    Connection.objects.all().delete()

    devices = Device.objects.all()

    # Find router
    router = devices.filter(device_type="router").first()

    if not router:
        print("No router found")
        return

    print(f"Router: {router.ip_address}")

    # Connect router to all other devices
    for device in devices:
        if device != router:
            Connection.objects.create(
                source=router,
                target=device,
                link_type="ethernet"
            )
            print(f"Connected {router.ip_address} → {device.ip_address}")
