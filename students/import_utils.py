"""
Utilities for student file import (.xlsx, .docx, .pdf).

Only columns whose headers match a known alias (or a custom school-settings label)
are saved. Unmapped columns (e.g. SING / signature) are ignored.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from reports.gujarati_labels import ALL_COLUMNS, LABELS

# Excel/XML line-break artifacts (e.g. _x000D_) that appear inside cell text
_EXCEL_ESCAPES = re.compile(r'_x00(?:0[dDaA]|09|0[bB])_?', re.IGNORECASE)

# Fields that may be written during import
STUDENT_IMPORT_FIELDS = frozenset({
    'roll_no', 'gr_no', 'name', 'village', 'mobile',
    'birth_date', 'school_entry_date', 'marks', 'gender',
    *(f'extra_{i}' for i in range(1, 21)),
})


def _excel_serial_to_date(value: float) -> date | None:
    """Convert Excel serial day number to Python date."""
    try:
        from datetime import timedelta
        epoch = date(1899, 12, 30)
        days = int(float(value))
        if 0 < days < 100000:
            return epoch + timedelta(days=days)
    except (ValueError, OverflowError, TypeError):
        pass
    return None


def parse_flexible_date(val_str: str, raw=None) -> date | None:
    """Parse dates from Excel/PDF (e.g. 2009/3/17, 17-03-2009, Excel datetime)."""
    if raw is not None:
        if isinstance(raw, datetime):
            return raw.date()
        if isinstance(raw, date):
            return raw
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            d = _excel_serial_to_date(raw)
            if d:
                return d

    val_str = clean_cell_value(val_str)
    if not val_str:
        return None

    formats = (
        '%d-%m-%Y', '%d/%m/%Y', '%d-%m-%y', '%d/%m/%y',
        '%Y-%m-%d', '%Y/%m/%d',
        '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S.%f',
        '%d-%b-%Y', '%d %b %Y',
    )
    for fmt in formats:
        try:
            return datetime.strptime(val_str, fmt).date()
        except ValueError:
            pass

    # 2009/3/17 or 2009-3-17 (single-digit month/day)
    m = re.match(r'^(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})$', val_str)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass

    m = re.match(r'^(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})$', val_str)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            pass

    return None


def excel_value_to_text(raw) -> str:
    """Convert Excel numeric cells to string (GR number, mobile, etc.)."""
    if raw is None:
        return ''
    if isinstance(raw, bool):
        return ''
    if isinstance(raw, int):
        return str(raw)
    if isinstance(raw, float):
        if raw != raw:  # NaN
            return ''
        rounded = round(raw)
        if abs(raw - rounded) < 1e-6:
            return str(int(rounded))
        return str(raw)
    return clean_cell_value(raw)


def cell_for_import(value):
    """Keep Excel dates/numbers as native types; clean text cells only."""
    if value is None:
        return ''
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    return clean_cell_value(value)


def clean_cell_value(value) -> str:
    """
    Remove hidden line breaks from Excel/Word/PDF cells.
    Fixes literal _x000D_ / _x000A_ strings and real \\r\\n characters.
    """
    if value is None:
        return ''
    text = str(value)
    text = _EXCEL_ESCAPES.sub(' ', text)
    text = text.replace('\r\n', ' ').replace('\r', ' ').replace('\n', ' ').replace('\t', ' ')
    return ' '.join(text.split()).strip()


def normalize_header(text: str) -> str:
    """Normalize header text for alias lookup (PDF/Word often use short forms)."""
    text = str(text).replace('\n', ' ').replace('\r', ' ')
    text = ' '.join(text.split()).strip().lower()
    while text and text[-1] in '.,;:!?':
        text = text[:-1].strip()
    return text


def trim_row(row: list) -> list:
    """Drop trailing empty cells (common in Word tables with merged columns)."""
    row = list(row)
    while row and not str(row[-1]).strip():
        row.pop()
    return row


def build_import_aliases(settings_dict: dict | None) -> dict[str, str]:
    """header text (normalized) -> Student model field name."""
    aliases: dict[str, str] = {
        # Roll number
        'ક્રમ': 'roll_no', 'ક્રમ નં': 'roll_no', 'ક્રમ નં.': 'roll_no',
        'રો.નં': 'roll_no', 'રો.નં.': 'roll_no', 'રો. નં.': 'roll_no',
        'રો. નં': 'roll_no', 'રોલ નં': 'roll_no', 'રોલ નં.': 'roll_no',
        'roll no': 'roll_no', 'roll_no': 'roll_no', 'rollno': 'roll_no',
        'roll number': 'roll_no', 'sno': 'roll_no', '#': 'roll_no',

        # Name
        'નામ': 'name', 'વિદ્યાર્થીનું નામ': 'name', 'vidyarthi naam': 'name',
        'name': 'name', 'student name': 'name', 'full name': 'name',

        # GR number (જી.આર. નં. — separate from SR.NO)
        'જી.આર': 'gr_no', 'જી.આર.': 'gr_no', 'જી.આર. નં': 'gr_no', 'જી.આર. નં.': 'gr_no',
        'gr no': 'gr_no',
        'gr.no': 'gr_no', 'gr_no': 'gr_no', 'gr. no.': 'gr_no',
        'gr no.': 'gr_no', 'grno': 'gr_no',

        # Village / contact / dates / marks / gender
        'ગ્રામ': 'village', 'ગામ': 'village', 'village': 'village', 'gram': 'village',
        'મોબાઇલ': 'mobile', 'મોબાઈલ': 'mobile', 'મોબાઇલ નં': 'mobile', 'મોબાઈલ નં': 'mobile',
        'મોબાઇલ નં.': 'mobile', 'mobile': 'mobile', 'phone': 'mobile',
        'contact': 'mobile', 'mob': 'mobile', 'mob.': 'mobile',
        'જન્મ': 'birth_date', 'જન્મ તા': 'birth_date', 'જન્મ તારીખ': 'birth_date',
        'birth date': 'birth_date', 'birth_date': 'birth_date',
        'dob': 'birth_date', 'date of birth': 'birth_date', 'janm': 'birth_date',
        'ગુણ': 'marks', 'marks': 'marks', 'marks/grade': 'marks', 'grade': 'marks',
        'જાતિ': 'gender', 'જાતી': 'gender', 'gender': 'gender', 'sex': 'gender', 'jati': 'gender',
        # School entry date (શાળા પ્રવેશ તારીખ)
        'શાળા પ્રવેશ': 'school_entry_date', 'શાળા પ્રવેશ તારીખ': 'school_entry_date',
        'શાળા પ્રવેશ તા': 'school_entry_date', 'પ્રવેશ તારીખ': 'school_entry_date',
        'પ્રવેશ તા': 'school_entry_date', 'school entry date': 'school_entry_date',
        'school_entry_date': 'school_entry_date', 'admission date': 'school_entry_date',
        'shkala pravesh': 'school_entry_date', 'school entry': 'school_entry_date',
        'praves tarikh': 'school_entry_date', 'pravesh tarikh': 'school_entry_date',
    }

    # Default Gujarati/English labels per field
    for col in ALL_COLUMNS:
        default_lbl = normalize_header(LABELS.get(col, col))
        if default_lbl:
            aliases[default_lbl] = col

    # School settings names override (e.g. HT.NO, SET.NO, રો.નં.) — wins over defaults
    if settings_dict:
        for col in ALL_COLUMNS:
            label_key = f'{col}_label'
            custom = settings_dict.get(label_key)
            if custom:
                custom_lbl = normalize_header(custom)
                if custom_lbl:
                    aliases[custom_lbl] = col

    # SR.NO → વધારાની કોલમ (ડિફોલ્ટ extra_1_label = SR.NO; સેટિંગમાં બદલી શકાય)
    sr_keys = {
        'sr.no', 'sr no', 'srno', 'એસ.આર', 'એસ.આર.', 'એસ.આર. નં', 'એસ.આર. નં.',
    }
    sr_field = 'extra_1'
    if settings_dict:
        for i in range(1, 21):
            lbl = normalize_header(settings_dict.get(f'extra_{i}_label') or '')
            if lbl in sr_keys:
                sr_field = f'extra_{i}'
                break
    for key in sr_keys:
        aliases[key] = sr_field

    return aliases


def _match_field(cell: str, aliases: dict[str, str]) -> str | None:
    """Exact header match only — prevents column data mixing."""
    key = normalize_header(cell)
    if not key:
        return None
    return aliases.get(key)


def detect_column_mapping(
    rows: list[list],
    aliases: dict[str, str],
    *,
    max_scan: int = 80,
) -> tuple[int, dict[int, str]]:
    """
    Find the header row and map column index -> model field.
    Must include the name column; other columns are optional (only if header matches).
    """
    best_idx = -1
    best_mapping: dict[int, str] = {}
    best_score = 0

    scan_limit = min(len(rows), max_scan)
    for row_idx in range(scan_limit):
        row = trim_row(rows[row_idx])
        temp: dict[int, str] = {}
        for col_idx, cell in enumerate(row):
            field = _match_field(cell, aliases)
            if field and field in STUDENT_IMPORT_FIELDS and field not in temp.values():
                temp[col_idx] = field
        if 'name' not in temp.values():
            continue
        score = len(temp)
        if score > best_score:
            best_score = score
            best_idx = row_idx
            best_mapping = temp

    return best_idx, best_mapping


def row_looks_like_header(row: list, aliases: dict[str, str]) -> bool:
    """True if this row matches ≥2 column headers (duplicate header on page 2)."""
    row = trim_row(row)
    hits = 0
    seen_fields: set[str] = set()
    for cell in row:
        field = _match_field(cell, aliases)
        if field and field not in seen_fields:
            seen_fields.add(field)
            hits += 1
    return hits >= 2 and 'name' in seen_fields


def extract_rows_from_upload(uploaded_file, file_name: str) -> list[list]:
    """Parse uploaded file into a list of table rows (strings)."""
    rows: list[list] = []
    file_name = file_name.lower()

    if file_name.endswith('.xlsx'):
        import openpyxl
        wb = openpyxl.load_workbook(uploaded_file, data_only=True)
        ws = wb.active
        rows = [
            trim_row([cell_for_import(c) for c in row])
            for row in ws.iter_rows(values_only=True)
        ]

    elif file_name.endswith('.docx'):
        import docx as python_docx
        doc = python_docx.Document(uploaded_file)
        best_table_rows: list[list] = []
        for table in doc.tables:
            table_rows: list[list] = []
            for row in table.rows:
                seen_ids: set[int] = set()
                cells: list[str] = []
                for cell in row.cells:
                    cell_id = id(cell._tc)
                    if cell_id not in seen_ids:
                        seen_ids.add(cell_id)
                        cells.append(clean_cell_value(cell.text))
                table_rows.append(trim_row(cells))
            table_rows = [r for r in table_rows if any(str(c).strip() for c in r)]
            if len(table_rows) > len(best_table_rows):
                best_table_rows = table_rows
        rows = best_table_rows

    elif file_name.endswith('.pdf'):
        rows = _extract_pdf_table_rows(uploaded_file)

    return [r for r in rows if any(str(c).strip() for c in r)]


def _extract_pdf_table_rows(uploaded_file) -> list[list]:
    """Extract the largest student table from a PDF (report / register)."""
    import pdfplumber

    best_rows: list[list] = []
    table_settings = {
        'vertical_strategy': 'lines',
        'horizontal_strategy': 'lines',
        'intersection_tolerance': 5,
    }

    strategies = [
        table_settings,
        {'vertical_strategy': 'text', 'horizontal_strategy': 'text'},
        {},
    ]

    with pdfplumber.open(uploaded_file) as pdf:
        for strategy in strategies:
            for page in pdf.pages:
                tables = page.extract_tables(strategy) or []
                for table in tables:
                    table_rows: list[list] = []
                    for row in table:
                        cleaned = trim_row([clean_cell_value(c) for c in row])
                        if any(cleaned):
                            table_rows.append(cleaned)
                    if len(table_rows) > len(best_rows):
                        best_rows = table_rows
            if len(best_rows) >= 2:
                break

    return best_rows


def parse_row_values(
    row: list,
    col_mapping: dict[int, str],
) -> dict[str, Any]:
    """Build a Student field dict from one data row (only mapped columns)."""
    data: dict[str, Any] = {}
    row = trim_row(row)

    for col_idx, field in col_mapping.items():
        if col_idx >= len(row):
            continue
        raw = row[col_idx]
        if isinstance(raw, (datetime, date)):
            val_str = ''
        elif isinstance(raw, (int, float)) and not isinstance(raw, bool):
            val_str = ''
        else:
            val_str = clean_cell_value(raw)
        if not val_str and not isinstance(raw, (datetime, date, int, float)):
            continue
        if val_str and val_str.lower() in ('none', 'null', '-', '—', 'n/a'):
            continue

        if field == 'roll_no':
            try:
                source = raw if isinstance(raw, (int, float)) and not isinstance(raw, bool) else val_str
                data[field] = int(float(source))
            except (ValueError, TypeError):
                continue
        elif field in ('birth_date', 'school_entry_date'):
            parsed = parse_flexible_date(val_str, raw)
            if parsed:
                data[field] = parsed
        else:
            if isinstance(raw, (int, float)) and not isinstance(raw, bool):
                text_val = excel_value_to_text(raw)
            else:
                text_val = val_str
            if text_val:
                data[field] = text_val

    return data


def import_students_from_rows(
    rows: list[list],
    teacher,
    aliases: dict[str, str],
) -> tuple[int, int, int, list[str]]:
    """
    Replace this teacher's student list with rows from the file (full overwrite).

    - Deletes all existing students for the teacher, then inserts file rows.
    - Row is saved only when the name column has a value.
    - Only mapped columns (headers that match DB/settings) are written.
    - Same roll number twice in one file: last row wins.

    Returns (added, removed_count, empty_name_skipped, mapped_field_names, date_fields_saved).
    date_fields_saved is e.g. {'birth_date': 58, 'school_entry_date': 40}.
    Raises ValueError('HEADER_NOT_FOUND') or ValueError('NO_DATA_ROWS').
    """
    from django.db import transaction
    from .models import Student

    header_row_idx, col_mapping = detect_column_mapping(rows, aliases)
    if header_row_idx < 0 or 'name' not in col_mapping.values():
        raise ValueError('HEADER_NOT_FOUND')

    mapped_fields = sorted(set(col_mapping.values()))
    pending: dict[int | str, dict] = {}
    skipped = 0
    next_auto_roll = 1

    for row in rows[header_row_idx + 1:]:
        if not any(str(c).strip() for c in row):
            continue
        if row_looks_like_header(row, aliases):
            continue

        data = parse_row_values(row, col_mapping)
        name = (data.get('name') or '').strip()
        if not name:
            skipped += 1
            continue

        roll_no = data.get('roll_no')
        if roll_no is None:
            while next_auto_roll in pending:
                next_auto_roll += 1
            roll_no = next_auto_roll
            next_auto_roll += 1

        save_data = {k: v for k, v in data.items() if k != 'roll_no'}
        pending[roll_no] = {'roll_no': roll_no, **save_data}

    if not pending:
        raise ValueError('NO_DATA_ROWS')

    with transaction.atomic():
        removed_count, _ = Student.objects.filter(teacher=teacher).delete()
        for item in pending.values():
            roll_no = item.pop('roll_no')
            Student.objects.create(teacher=teacher, roll_no=roll_no, **item)

    fields_saved = {
        'birth_date': sum(1 for item in pending.values() if item.get('birth_date')),
        'school_entry_date': sum(1 for item in pending.values() if item.get('school_entry_date')),
        'gr_no': sum(1 for item in pending.values() if item.get('gr_no')),
        'mobile': sum(1 for item in pending.values() if item.get('mobile')),
    }

    return len(pending), removed_count, skipped, mapped_fields, fields_saved


IMPORT_FIELD_LABELS = {
    'birth_date': 'જન્મ તારીખ',
    'school_entry_date': 'શાળા પ્રવેશ તારીખ',
    'gr_no': 'જી.આર. નં.',
    'mobile': 'મોબાઇલ',
}
