# s:\school\reports\gujarati_labels.py
"""
G4: Gujarati Labels — ONE source of truth.

ALL report engines (PDF, Excel, Word) import from here.
NEVER hardcode Gujarati text anywhere else in the project.
"""

# ── Field Labels ────────────────────────────────────────────────────────────────
LABELS = {
    'roll_no'           : 'ક્રમ નં.',
    'gr_no'             : 'જી.આર. નં.',
    'name'              : 'વિદ્યાર્થીનું નામ',
    'village'           : 'ગામ',
    'mobile'            : 'મોબાઇલ',
    'birth_date'        : 'જન્મ તારીખ',
    'school_entry_date' : 'શાળા પ્રવેશ તારીખ',
    'marks'             : 'ગુણ',
    'gender'            : 'જાતિ',
    'extra_1'           : 'વધારાની માહિતી ૧',
    'extra_2'           : 'વધારાની માહિતી ૨',
    'extra_3'           : 'વધારાની માહિતી ૩',
    'extra_4'           : 'વધારાની માહિતી ૪',
    'extra_5'           : 'વધારાની માહિતી ૫',
    'extra_6'           : 'વધારાની માહિતી ૬',
    'extra_7'           : 'વધારાની માહિતી ૭',
    'extra_8'           : 'વધારાની માહિતી ૮',
    'extra_9'           : 'વધારાની માહિતી ૯',
    'extra_10'          : 'વધારાની માહિતી ૧૦',
}

# Extra columns 11–20 (defaults; override via School Settings)
for _n in range(11, 21):
    LABELS[f'extra_{_n}'] = f'વધારાની માહિતી {_n}'

# ── Gender Choices (Gujarati) ───────────────────────────────────────────────────
GENDER_CHOICES = {
    'M': 'છોકરો',
    'F': 'છોકરી',
    'O': 'અન્ય',
}

# ── UI Labels (used in templates & forms) ──────────────────────────────────────
UI_LABELS = {
    'add_student'       : 'વિદ્યાર્થી ઉમેરો',
    'edit_student'      : 'વિદ્યાર્થી સુધારો',
    'delete_student'    : 'વિદ્યાર્થી કાઢો',
    'student_list'      : 'વિદ્યાર્થી યાદી',
    'generate_report'   : 'અહેવાલ બનાવો',
    'download_pdf'      : 'PDF ડાઉનલોડ',
    'download_excel'    : 'Excel ડાઉનલોડ',
    'download_word'     : 'Word ડાઉનલોડ',
    'school_settings'   : 'શાળા સેટિંગ',
    'save_template'     : 'ટેમ્પ્લેટ સાચવો',
    'load_template'     : 'ટેમ્પ્લેટ લોડ કરો',
    'dashboard'         : 'ડૅશબોર્ડ',
    'login'             : 'પ્રવેશ',
    'logout'            : 'બહાર નીકળો',
    'search'            : 'શોધો',
    'save'              : 'સાચવો',
    'cancel'            : 'રદ કરો',
    'confirm_delete'    : 'શું તમે ખરેખર કાઢવા માંગો છો?',
    'no_students'       : 'કોઈ વિદ્યાર્થી મળ્યા નહીં',
    'select_columns'    : 'કૉલમ પસંદ કરો',
    'select_all'        : 'બધા પસંદ કરો',
    'report_builder'    : 'અહેવાલ નિર્માણ',
}

# ── All available column fields in display order ────────────────────────────────
ALL_COLUMNS = [
    'roll_no', 'gr_no', 'name',
    'village', 'mobile', 'birth_date', 'school_entry_date',
    'marks', 'gender',
    *[f'extra_{i}' for i in range(1, 21)],
]

def get_label(field_key: str) -> str:
    """Return Gujarati label for a field key. Falls back to the key itself."""
    return LABELS.get(field_key, field_key)

def get_labels_for_columns(columns: list) -> dict:
    """Return {field: gujarati_label} for a list of column keys."""
    return {col: LABELS.get(col, col) for col in columns}
