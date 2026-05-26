"""Remove Excel _x000D_ artifacts from all student text fields."""
from django.core.management.base import BaseCommand

from students.import_utils import clean_cell_value
from students.models import Student

TEXT_FIELDS = [
    'gr_no', 'name', 'village', 'mobile', 'marks', 'gender',
    *(f'extra_{i}' for i in range(1, 21)),
    *(f'extra_{i}' for i in range(1, 21)),
]


class Command(BaseCommand):
    help = 'Clean _x000D_ and hidden line breaks from student records'

    def handle(self, *args, **options):
        updated = 0
        for student in Student.objects.all():
            changed = False
            for field in TEXT_FIELDS:
                val = getattr(student, field, None)
                if not val:
                    continue
                cleaned = clean_cell_value(val)
                if cleaned != val:
                    setattr(student, field, cleaned or None)
                    changed = True
            if changed:
                student.save()
                updated += 1
        self.stdout.write(self.style.SUCCESS(f'Cleaned {updated} student(s).'))
