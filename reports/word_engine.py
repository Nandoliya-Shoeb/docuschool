import io
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reports.utils import build_column_data, format_row

def set_gujarati_font(run, font_name="Shruti"):
    """
    Sets the font for complex scripts (Gujarati) using OpenXML.
    This is required for Word to properly render Indic languages.
    """
    run.font.name = font_name
    r = run._r
    rPr = r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)
    rFonts.set(qn('w:eastAsia'), font_name)
    rFonts.set(qn('w:cs'), font_name) # w:cs = Complex Script
    rPr.append(rFonts)

def set_table_borders(table):
    """
    Add full borders to all cells in a Word table using OpenXML.
    """
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), 'auto')
        tblBorders.append(border)
    tblPr.append(tblBorders)

def generate_word(students, column_keys, settings):
    """
    Generates a Word document with a dynamic table containing Gujarati data.
    """
    doc = Document()
    
    # Auto-Orientation: Switch to Landscape if there are many columns
    if len(column_keys) > 5:
        section = doc.sections[0]
        new_width, new_height = section.page_height, section.page_width
        section.page_width = new_width
        section.page_height = new_height
        section.orientation = 1  # WD_ORIENT.LANDSCAPE
    
    # 1. School Header (No borders, centered)
    school_name = settings.get('school_name', '')
    if school_name:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(school_name)
        run.font.size = Pt(16)
        run.font.bold = True
        set_gujarati_font(run)
        
    # Sub-header Table (Year, Class, Teacher)
    sub_table = doc.add_table(rows=1, cols=3)
    sub_table.autofit = True
    
    cells = sub_table.rows[0].cells
    
    p_year = cells[0].paragraphs[0]
    p_year.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run_year = p_year.add_run(f"વર્ષ-{settings.get('academic_year', '')}")
    run_year.font.size = Pt(11)
    set_gujarati_font(run_year)
    
    p_class = cells[1].paragraphs[0]
    p_class.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_class = p_class.add_run(settings.get('class_name', ''))
    run_class.font.size = Pt(11)
    set_gujarati_font(run_class)
    
    p_teacher = cells[2].paragraphs[0]
    p_teacher.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_teacher = p_teacher.add_run(f"વર્ગ શિક્ષક- {settings.get('teacher_name', '')}")
    run_teacher.font.size = Pt(11)
    set_gujarati_font(run_teacher)
    
    header_text = settings.get('header_text', '')
    if header_text:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(header_text)
        run.font.size = Pt(11)
        set_gujarati_font(run)

    # Blank paragraph for spacing
    doc.add_paragraph()

    # 2. Dynamic Table
    labels_dict = build_column_data(column_keys, settings)
    headers = [labels_dict[col] for col in column_keys]
    
    table = doc.add_table(rows=1, cols=len(column_keys))
    set_table_borders(table)
    
    # Populate Header Row
    hdr_cells = table.rows[0].cells
    for i, header_text in enumerate(headers):
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(header_text)
        run.font.bold = True
        run.font.size = Pt(10)
        set_gujarati_font(run)

    # Populate Data Rows
    for student in students:
        row_cells = table.add_row().cells
        row_data = format_row(student, column_keys)
        for i, val in enumerate(row_data):
            p = row_cells[i].paragraphs[0]
            col_key = column_keys[i]
            
            if i == 0 or col_key in ['roll_no', 'gr_no', 'attendance', 'marks']:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                
            run = p.add_run(str(val))
            run.font.size = Pt(10)
            set_gujarati_font(run)

    # Return buffer
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
