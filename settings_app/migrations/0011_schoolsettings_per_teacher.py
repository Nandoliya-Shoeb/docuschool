# Per-teacher school settings (copy existing global row for each user)

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def copy_settings_per_user(apps, schema_editor):
    SchoolSettings = apps.get_model('settings_app', 'SchoolSettings')
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))

    template = SchoolSettings.objects.filter(teacher__isnull=True).first()
    if not template:
        return

    skip = {'id', 'pk', 'teacher'}
    field_names = [
        f.name for f in SchoolSettings._meta.fields
        if f.name not in skip and not f.many_to_many
    ]

    for user in User.objects.all():
        if SchoolSettings.objects.filter(teacher_id=user.pk).exists():
            continue
        data = {name: getattr(template, name) for name in field_names}
        data['teacher_id'] = user.pk
        SchoolSettings.objects.create(**data)

    SchoolSettings.objects.filter(teacher__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('settings_app', '0010_remove_sr_no_label_sr_to_extra1'),
    ]

    operations = [
        migrations.AddField(
            model_name='schoolsettings',
            name='teacher',
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='school_settings',
                to=settings.AUTH_USER_MODEL,
                verbose_name='શિક્ષક',
            ),
        ),
        migrations.RunPython(copy_settings_per_user, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='schoolsettings',
            name='teacher',
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='school_settings',
                to=settings.AUTH_USER_MODEL,
                verbose_name='શિક્ષક',
            ),
        ),
    ]
