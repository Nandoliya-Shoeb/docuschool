# Generated manually — copy legacy sr_no into extra_1

from django.db import migrations


def copy_sr_no_to_extra1(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    for student in Student.objects.exclude(sr_no__isnull=True).exclude(sr_no=''):
        if not (student.extra_1 or '').strip():
            student.extra_1 = student.sr_no
            student.save(update_fields=['extra_1'])


class Migration(migrations.Migration):

    dependencies = [
        ('students', '0008_extra_columns_20'),
    ]

    operations = [
        migrations.RunPython(copy_sr_no_to_extra1, migrations.RunPython.noop),
    ]
