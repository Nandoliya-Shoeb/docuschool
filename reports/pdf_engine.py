import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, portrait, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reports.gujarati_pdf_helper import register_gujarati_font
from reports.utils import build_column_data, format_row, auto_orientation, auto_font_size

class SmartPDFEngine:
    def __init__(self, settings, orientation='auto', column_keys=None):
        self.settings = settings
        self.column_keys = column_keys or []
        self.n_cols = len(self.column_keys)
        
        # Determine orientation
        if orientation == 'auto':
            self.orientation_mode = auto_orientation(self.n_cols)
        else:
            self.orientation_mode = orientation
            
        self.pagesize = landscape(A4) if self.orientation_mode == 'landscape' else portrait(A4)
        
        # Register Gujarati font (called first always)
        self.font_name = register_gujarati_font()
        
        # Setup styles
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name='GujaratiSubHeader',
            fontName=self.font_name,
            fontSize=12,
            alignment=TA_CENTER,
            spaceAfter=12
        ))
        
        self.font_size = auto_font_size(self.n_cols)

    def _build_header(self):
        """Builds the header flowables without borders."""
        elements = []
        # In this approach, we draw the main School Name header using canvas in page callbacks
        # so it repeats on every page. We only put sub-headers here if needed.
        header_text = self.settings.get('header_text', '')
        if header_text:
            elements.append(Paragraph(header_text, self.styles['GujaratiSubHeader']))
            elements.append(Spacer(1, 10))
        return elements

    def _build_table(self, students):
        """Builds the table with data and borders. Table headers repeat on page break."""
        labels_dict = build_column_data(self.column_keys, self.settings)
        headers = [labels_dict[col] for col in self.column_keys]
        
        data = [headers]
        
        for student in students:
            row = format_row(student, self.column_keys)
            data.append(row)
            
        padding = 6 if self.n_cols <= 8 else 3
        
        table_style = TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), self.font_size),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # Header styling
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F1F5F9')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
            ('FONTSIZE', (0, 0), (-1, 0), self.font_size + 1),
            
            # Full borders
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E2E8F0')),
            
            # Padding
            ('TOPPADDING', (0, 0), (-1, -1), padding),
            ('BOTTOMPADDING', (0, 0), (-1, -1), padding),
            ('LEFTPADDING', (0, 0), (-1, -1), padding),
            ('RIGHTPADDING', (0, 0), (-1, -1), padding),
        ])
        
        # repeatRows=1 ensures table header repeats across page breaks
        t = Table(data, repeatRows=1)
        t.setStyle(table_style)
        
        return t

    def generate(self, students):
        """Generates the PDF and returns a bytes buffer."""
        buffer = io.BytesIO()
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=self.pagesize,
            rightMargin=30,
            leftMargin=30,
            topMargin=80,    # Extra margin for repeating header
            bottomMargin=40
        )
        
        elements = []
        elements.extend(self._build_header())
        
        if students:
            elements.append(self._build_table(students))
        else:
            elements.append(Paragraph("કોઈ વિદ્યાર્થી માહિતી ઉપલબ્ધ નથી.", self.styles['GujaratiSubHeader']))

        def add_header_footer(canvas, doc):
            canvas.saveState()
            
            # Draw Header (School Name)
            school_name = self.settings.get('school_name', '')
            if school_name:
                canvas.setFont(self.font_name, 16)
                canvas.drawCentredString(self.pagesize[0] / 2.0, self.pagesize[1] - 35, school_name)
            
            # Draw Sub-Header (Academic Year, Class, Teacher Name)
            canvas.setFont(self.font_name, 11)
            year = f"વર્ષ-{self.settings.get('academic_year', '')}"
            class_name = self.settings.get('class_name', '')
            teacher = f"વર્ગ શિક્ષક- {self.settings.get('teacher_name', '')}"
            
            y_pos = self.pagesize[1] - 55
            canvas.drawString(35, y_pos, year)
            canvas.drawCentredString(self.pagesize[0] / 2.0, y_pos, class_name)
            canvas.drawRightString(self.pagesize[0] - 35, y_pos, teacher)
            
            # Draw Footer
            canvas.setFont(self.font_name, 9)
            canvas.setFillColor(colors.HexColor('#64748B'))
            
            footer_text = self.settings.get('footer_text', '')
            if footer_text:
                canvas.drawString(30, 20, footer_text)
                
            page_num = f"પેજ {doc.page}"
            canvas.drawRightString(self.pagesize[0] - 30, 20, page_num)
            canvas.restoreState()

        doc.build(
            elements,
            onFirstPage=add_header_footer,
            onLaterPages=add_header_footer
        )
        
        buffer.seek(0)
        return buffer
