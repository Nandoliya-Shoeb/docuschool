# Generated manually — SR.NO moved to વધારાની કોલમ (extra_1)

from django.db import migrations, models


def move_sr_label_to_extra1(apps, schema_editor):
    SchoolSettings = apps.get_model('settings_app', 'SchoolSettings')
    old_extra_default = 'વધારાની માહિતી ૧'
    for row in SchoolSettings.objects.all():
        sr_label = getattr(row, 'sr_no_label', None) or 'SR.NO'
        if not row.extra_1_label or row.extra_1_label == old_extra_default:
            row.extra_1_label = sr_label
            row.save(update_fields=['extra_1_label'])


class Migration(migrations.Migration):

    dependencies = [
        ('settings_app', '0009_extra_columns_20'),
    ]

    operations = [
        migrations.RunPython(move_sr_label_to_extra1, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='schoolsettings',
            name='sr_no_label',
        ),
        migrations.AlterField(
            model_name='schoolsettings',
            name='extra_1_label',
            field=models.CharField(
                default='SR.NO',
                max_length=50,
                verbose_name='વધારાની કોલમ ૧ નું નામ',
            ),
        ),
    ]
