import csv

from django.core.management.base import BaseCommand
from core.models import Division

class Command(BaseCommand):
    help = "Import Divisions from CSV"

    def handle(self, *args, **kwargs):
        with open('divisions.csv', newline='',encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            count = 0
            for row in reader:
                print(row)

                division, created = (
                    Division.objects.get_or_create(
                        name = row['name'].strip()
                    )
                )

                if created:
                    count +=1

        self.stdout.write(
            self.style.SUCCESS(
                f"{count} divisions imported successfully."
            )
        )