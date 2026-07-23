import csv

from django.core.management.base import BaseCommand
from core.models import EmployeeType

class Command(BaseCommand):
    help = "Import employee type from CSV"

    def handle(self, *args, **kwargs):
        with open('employee_types.csv', newline='', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)

            count = 0

            for row in reader:
                employee_type, created = (
                    EmployeeType.objects.get_or_create(
                        name = row['name'].strip()
                    )
                )

                if created:
                    count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'{count} employee types imported successfully.'
            )
        )