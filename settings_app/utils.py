"""Per-teacher school settings helpers."""

from __future__ import annotations

from django.contrib.auth.models import User

from school_automation.academic_year import current_academic_year

from .models import SchoolSettings


def _default_settings() -> dict:
    return {
        'school_name': 'શાળા સ્વચાલન સિસ્ટમ',
        'academic_year': current_academic_year(),
    }


class _TemplateSettings:
    """Read-only defaults for templates when user is not logged in."""

    school_name = 'શાળા સ્વચાલન સિસ્ટમ'
    academic_year = ''  # set per request in context processor
    teacher_name = ''
    class_name = ''
    roll_no_label = 'ક્રમ નં.'
    gr_no_label = 'જી.આર. નં.'
    name_label = 'વિદ્યાર્થીનું નામ'
    village_label = 'ગામ'
    mobile_label = 'મોબાઇલ'
    birth_date_label = 'જન્મ તારીખ'
    school_entry_date_label = 'શાળા પ્રવેશ તારીખ'
    marks_label = 'ગુણ'
    gender_label = 'જાતિ'
    extra_1_label = 'SR.NO'


for _i in range(2, 21):
    setattr(_TemplateSettings, f'extra_{_i}_label', f'વધારાની માહિતી {_i}')

TEMPLATE_DEFAULTS = _TemplateSettings()


def sync_academic_year(settings_obj: SchoolSettings) -> SchoolSettings:
    """Keep stored year in sync with calendar (2026 → 2026-27, etc.)."""
    year = current_academic_year()
    if settings_obj.academic_year != year:
        settings_obj.academic_year = year
        settings_obj.save(update_fields=['academic_year'])
    return settings_obj


def get_or_create_school_settings(user: User | None) -> SchoolSettings | None:
    """Return settings for this teacher; create defaults on first visit."""
    if not user or not getattr(user, 'is_authenticated', False):
        return None
    settings_obj, _created = SchoolSettings.objects.get_or_create(
        teacher=user,
        defaults=_default_settings(),
    )
    return sync_academic_year(settings_obj)


def school_settings_to_dict(settings_obj: SchoolSettings) -> dict:
    """Serialize SchoolSettings for reports/import."""
    data = {
        'school_name': settings_obj.school_name,
        'academic_year': current_academic_year(),
        'teacher_name': settings_obj.teacher_name or '',
        'class_name': settings_obj.class_name or '',
        'roll_no_label': settings_obj.roll_no_label,
        'gr_no_label': settings_obj.gr_no_label,
        'name_label': settings_obj.name_label,
        'village_label': settings_obj.village_label,
        'mobile_label': settings_obj.mobile_label,
        'birth_date_label': settings_obj.birth_date_label,
        'school_entry_date_label': settings_obj.school_entry_date_label,
        'marks_label': settings_obj.marks_label,
        'gender_label': settings_obj.gender_label,
    }
    for i in range(1, 21):
        data[f'extra_{i}_label'] = getattr(settings_obj, f'extra_{i}_label')
    return data
