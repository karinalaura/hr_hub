import csv
from typing import Any

from django.core.management.base import BaseCommand
from core.models import StationUnit

class Command(BaseCommand):
    help = "Import Stations from CSV"
    def handle(self, *args, **kwargs):
        with open('stations.csv', newline='', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            count = 0
            for row in reader:
                station, created = (
                    StationUnit.objects.get_or_create(
                        name=row['name'].strip()
                    )
                )
                if created:
                    count += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'{count} stations imported successfully.'
            )
        )