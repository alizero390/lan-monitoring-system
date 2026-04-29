from django.core.management.base import BaseCommand
from network.scanner import scan_network


class Command(BaseCommand):
    help = "Run scheduled LAN scan"

    def handle(self, *args, **kwargs):

        self.stdout.write("Starting scheduled scan...")

        scan_network("192.168.0.0/24")

        self.stdout.write(
            self.style.SUCCESS("Scheduled scan completed.")
        )
