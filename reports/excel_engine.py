import io
from datetime import date, datetime

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from reports.utils import build_column_data, format_row

def generate_excel(students, column_keys, settings):
    """
    Generates an Excel workbook for the given students and columns.
    Uses 'Shruti' font for Gujarati text rendering in Excel.
    Returns a BytesIO buffer.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Student Report"

    # Define Fonts
    header_font = Font(name='Shruti', size=16, bold=True)
    sub_header_font = Font(name='Shruti', size=12, bold=True)
    col_header_font = Font(name='Shruti', size=12, bold=True, color='FFFFFF')
    data_font = Font(name='Shruti', size=12)

    # Define Alignments
    center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)

    # Define Borders
    thin = Side(border_style="thin", color="000000")
    full_border = Border(top=thin, left=thin, right=thin, bottom=thin)

    # Define Fills
    header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
    alt_row_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

    current_row = 1

    # 1. School Header
    school_name = settings.get('school_name', '')
    total_cols = max(len(column_keys), 1)
    
    if school_name:
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=total_cols)
        cell = ws.cell(row=current_row, column=1, value=school_name)
        cell.font = header_font
        cell.alignment = center_align
        current_row += 1

    # Sub-header: Academic Year | Class | Teacher
    year = f"વર્ષ-{settings.get('academic_year', '')}"
    class_name = settings.get('class_name', '')
    teacher = f"વર્ગ શિક્ષક- {settings.get('teacher_name', '')}"
    sub_header_val = f"{year}        {class_name}        {teacher}"
    
    ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=total_cols)
    cell = ws.cell(row=current_row, column=1, value=sub_header_val)
    cell.font = sub_header_font
    cell.alignment = center_align
    current_row += 1

    # Blank row separator
    current_row += 1

    # 2. Column Headers
    labels_dict = build_column_data(column_keys, settings)
    headers = [labels_dict[col] for col in column_keys]
    
    col_idx = 1
    for header in headers:
        cell = ws.cell(row=current_row, column=col_idx, value=header)
        cell.font = col_header_font
        cell.alignment = center_align
        cell.border = full_border
        cell.fill = header_fill
        col_idx += 1

    # Freeze panes below the column headers
    ws.freeze_panes = f"A{current_row + 1}"
    current_row += 1

    # 3. Data Rows
    for i, student in enumerate(students):
        row_data = format_row(student, column_keys)
        col_idx = 1
        is_alt = (i % 2 != 0)
        
        for val in row_data:
            col_key = column_keys[col_idx - 1]
            raw_val = getattr(student, col_key, val)
            if col_key in ('birth_date', 'school_entry_date') and isinstance(raw_val, date):
                cell = ws.cell(row=current_row, column=col_idx, value=raw_val)
                cell.number_format = 'DD/MM/YYYY'
            else:
                cell = ws.cell(row=current_row, column=col_idx, value=val)
            cell.font = data_font

            if col_idx == 1 or col_key in ['roll_no', 'gr_no', 'attendance', 'marks']:
                cell.alignment = center_align
            else:
                cell.alignment = left_align
                
            cell.border = full_border
            if is_alt:
                cell.fill = alt_row_fill
            col_idx += 1
            
        current_row += 1

    # 4. Auto Column Width
    for col in range(1, len(column_keys) + 1):
        col_letter = get_column_letter(col)
        max_length = 0
        for cell in ws[col_letter]:
            try:
                # Calculate approximate length, treating Gujarati chars well
                if cell.value:
                    val_len = len(str(cell.value))
                    if val_len > max_length:
                        max_length = val_len
            except:
                pass
        
        adjusted_width = (max_length * 1.2) + 2
        if adjusted_width < 12:
            adjusted_width = 12
        if adjusted_width > 50:
            adjusted_width = 50
        ws.column_dimensions[col_letter].width = adjusted_width

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
