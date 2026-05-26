# s:\school\reports\utils.py
"""
Reusable utilities for all report engines.
Build once — import everywhere.
"""

from django.conf import settings

from school_automation.academic_year import current_academic_year
from .gujarati_labels import LABELS, ALL_COLUMNS, get_labels_for_columns


def get_school_settings(user=None) -> dict:
    """
    Fetch this teacher's SchoolSettings as a plain dict.
    Used by reports/import. Pass request.user when available.
    """
    try:
        from settings_app.utils import get_or_create_school_settings, school_settings_to_dict
        s = get_or_create_school_settings(user)
        if s:
            return school_settings_to_dict(s)
    except Exception:
        pass
    
    defaults = {
        'school_name'   : 'શાળાનું નામ',
        'academic_year': current_academic_year(),
        'teacher_name'  : '',
        'class_name'    : '',
        'roll_no_label'           : 'ક્રમ નં.',
        'gr_no_label'             : 'જી.આર. નં.',
        'name_label'              : 'વિદ્યાર્થીનું નામ',
        'village_label'           : 'ગામ',
        'mobile_label'            : 'મોબાઇલ',
        'birth_date_label'        : 'જન્મ તારીખ',
        'school_entry_date_label' : 'શાળા પ્રવેશ તારીખ',
        'marks_label'             : 'ગુણ',
        'gender_label'            : 'જાતિ',
    }
    for i in range(1, 21):
        defaults[f'extra_{i}_label'] = LABELS.get(f'extra_{i}', f'વધારાની માહિતી {i}')
    return defaults


def get_students(teacher=None, queryset=None):
    """
    Return filtered student queryset.
    If teacher provided, filters by that teacher.
    If queryset provided, uses it directly.
    """
    from students.models import Student
    
    if queryset is not None:
        return queryset
    
    if teacher and not teacher.is_staff:
        return Student.objects.filter(teacher=teacher).order_by('roll_no')
    
    return Student.objects.all().order_by('roll_no')


def build_column_data(columns: list, settings_dict: dict = None) -> dict:
    """
    Build {field_name: gujarati_label} for selected columns.
    Uses settings_dict to override labels for extra fields if provided.
    """
    labels = get_labels_for_columns(columns)
    
    if settings_dict:
        # Check for overrides for ALL columns
        from .gujarati_labels import ALL_COLUMNS
        for col in ALL_COLUMNS:
            label_key = f'{col}_label'
            if col in labels and settings_dict.get(label_key):
                labels[col] = settings_dict[label_key]
                
    return labels


def format_row(student, columns: list) -> list:
    """
    Extract values from a student object for the given columns.
    Handles date formatting and None values gracefully.
    
    Args:
        student: Student model instance
        columns: List of field name strings
    Returns:
        List of string values in column order
    """
    from datetime import date
    
    values = []
    for col in columns:
        val = getattr(student, col, '')
        
        # Format dates
        if isinstance(val, date):
            val = val.strftime('%d/%m/%Y')
        
        # Handle None/empty
        if val is None:
            val = ''
        
        # Translate gender codes
        if col == 'gender':
            gender_map = {'M': 'છોકરો', 'F': 'છોકરી', 'O': 'અન્ય'}
            val = gender_map.get(str(val), val)
        
        values.append(str(val))
    
    return values


def auto_orientation(n_cols: int) -> str:
    """
    Determine best PDF orientation based on column count.
    ≤5 columns → Portrait | >5 columns → Landscape
    """
    return 'landscape' if n_cols > 5 else 'portrait'


def auto_font_size(n_cols: int) -> int:
    """
    Determine appropriate font size based on column count.
    More columns → smaller font for compact mode.
    """
    if n_cols <= 4:
        return 12
    elif n_cols <= 6:
        return 10
    elif n_cols <= 9:
        return 9
    else:
        return 8  # compact mode for >8 columns


def auto_col_width(n_cols: int, page_width: float) -> float:
    """
    Calculate equal column width based on page width and column count.
    Leaves margin on both sides.
    """
    margin = 50  # points
    usable_width = page_width - (2 * margin)
    return usable_width / n_cols


def get_gujarati_font_path() -> str:
    """Return the absolute path to the Gujarati TTF font file."""
    return str(settings.GUJARATI_FONT_PATH)
