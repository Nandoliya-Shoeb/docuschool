import copy
from school_automation.academic_year import current_academic_year

from .utils import TEMPLATE_DEFAULTS, get_or_create_school_settings


def school_settings(request):
    """Per-teacher settings in templates."""
    year = current_academic_year()
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        settings_obj = get_or_create_school_settings(user)
        if settings_obj:
            return {'school_settings': settings_obj, 'academic_year': year}
    fallback = copy.copy(TEMPLATE_DEFAULTS)
    fallback.academic_year = year
    return {'school_settings': fallback, 'academic_year': year}

