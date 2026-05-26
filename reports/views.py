from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .gujarati_labels import LABELS, ALL_COLUMNS, UI_LABELS
from .column_order import parse_column_order_from_post
from templates_engine.models import ReportTemplate
import json

@login_required
def report_builder(request):
    templates = ReportTemplate.objects.filter(teacher=request.user)
    
    # Handle loading a template
    template_id = request.GET.get('load')
    loaded_template = None
    if template_id:
        loaded_template = get_object_or_404(ReportTemplate, id=template_id, teacher=request.user)
        
    # Quick Generate via GET (from dashboard)
    gen_format = request.GET.get('generate')
    if gen_format and loaded_template:
        from .utils import get_school_settings, get_students
        from django.http import HttpResponse, FileResponse
        
        students = get_students(teacher=request.user)
        settings = get_school_settings(request.user)
        
        if gen_format == 'pdf':
            from .pdf_engine import SmartPDFEngine
            from urllib.parse import quote
            engine = SmartPDFEngine(settings=settings, orientation=loaded_template.orientation, column_keys=loaded_template.column_order)
            pdf_buffer = engine.generate(students)
            content = pdf_buffer.getvalue()
            response = HttpResponse(content, content_type='application/pdf')
            encoded_filename = quote(f"{loaded_template.name}.pdf")
            response['Content-Disposition'] = f"attachment; filename=\"student_report.pdf\"; filename*=UTF-8''{encoded_filename}"
            response['Content-Length'] = len(content)
            response['Content-Transfer-Encoding'] = 'binary'
            return response
            
        elif gen_format == 'excel':
            from .excel_engine import generate_excel
            from urllib.parse import quote
            excel_buffer = generate_excel(students, loaded_template.column_order, settings)
            content = excel_buffer.getvalue()
            response = HttpResponse(content, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            encoded_filename = quote(f"{loaded_template.name}.xlsx")
            response['Content-Disposition'] = f"attachment; filename=\"student_report.xlsx\"; filename*=UTF-8''{encoded_filename}"
            response['Content-Length'] = len(content)
            response['Content-Transfer-Encoding'] = 'binary'
            return response
            
        elif gen_format == 'word':
            from .word_engine import generate_word
            from urllib.parse import quote
            word_buffer = generate_word(students, loaded_template.column_order, settings)
            content = word_buffer.getvalue()
            response = HttpResponse(content, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            encoded_filename = quote(f"{loaded_template.name}.docx")
            response['Content-Disposition'] = f"attachment; filename=\"student_report.docx\"; filename*=UTF-8''{encoded_filename}"
            response['Content-Length'] = len(content)
            response['Content-Transfer-Encoding'] = 'binary'
            return response
    
    if request.method == 'POST':
        # Save Template Logic
        if 'save_template' in request.POST:
            name = request.POST.get('template_name')
            selected_cols = request.POST.getlist('columns')
            col_order = parse_column_order_from_post(request.POST)
            orientation = request.POST.get('orientation', 'auto')
            
            if not name:
                messages.error(request, 'મહેરબાની કરીને ટેમ્પ્લેટનું નામ આપો.')
            elif not selected_cols:
                messages.error(request, 'મહેરબાની કરીને ઓછામાં ઓછી એક કૉલમ પસંદ કરો.')
            else:
                ReportTemplate.objects.create(
                    name=name,
                    selected_columns=selected_cols,
                    column_order=col_order,
                    orientation=orientation,
                    teacher=request.user
                )
                messages.success(request, 'ટેમ્પ્લેટ સફળતાપૂર્વક સાચવવામાં આવ્યું.')
                return redirect('reports:builder')
                
        elif 'generate_pdf' in request.POST:
            from .pdf_engine import SmartPDFEngine
            from .utils import get_school_settings, get_students
            from django.http import HttpResponse, FileResponse
            
            col_order = parse_column_order_from_post(request.POST)
            orientation = request.POST.get('orientation', 'auto')
            
            if not col_order:
                messages.error(request, 'અહેવાલ માટે ઓછામાં ઓછી એક કૉલમ પસંદ કરો.')
                return redirect('reports:builder')
                
            students = get_students(teacher=request.user)
            settings = get_school_settings(request.user)
            
            engine = SmartPDFEngine(settings=settings, orientation=orientation, column_keys=col_order)
            pdf_buffer = engine.generate(students)
            
            content = pdf_buffer.getvalue()
            response = HttpResponse(content, content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="student_report.pdf"'
            response['Content-Length'] = len(content)
            response['Content-Transfer-Encoding'] = 'binary'
            return response
            
        elif 'generate_excel' in request.POST:
            from .excel_engine import generate_excel
            from .utils import get_school_settings, get_students
            from django.http import HttpResponse, FileResponse
            
            col_order = parse_column_order_from_post(request.POST)
            
            if not col_order:
                messages.error(request, 'અહેવાલ માટે ઓછામાં ઓછી એક કૉલમ પસંદ કરો.')
                return redirect('reports:builder')
                
            students = get_students(teacher=request.user)
            settings = get_school_settings(request.user)
            
            excel_buffer = generate_excel(students, col_order, settings)
            
            content = excel_buffer.getvalue()
            response = HttpResponse(content, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = 'attachment; filename="student_report.xlsx"'
            response['Content-Length'] = len(content)
            response['Content-Transfer-Encoding'] = 'binary'
            return response
            
        elif 'generate_word' in request.POST:
            from .word_engine import generate_word
            from .utils import get_school_settings, get_students
            from django.http import HttpResponse, FileResponse
            
            col_order = parse_column_order_from_post(request.POST)
            
            if not col_order:
                messages.error(request, 'અહેવાલ માટે ઓછામાં ઓછી એક કૉલમ પસંદ કરો.')
                return redirect('reports:builder')
                
            students = get_students(teacher=request.user)
            settings = get_school_settings(request.user)
            
            word_buffer = generate_word(students, col_order, settings)
            
            content = word_buffer.getvalue()
            response = HttpResponse(content, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            response['Content-Disposition'] = 'attachment; filename="student_report.docx"'
            response['Content-Length'] = len(content)
            response['Content-Transfer-Encoding'] = 'binary'
            return response

    from .utils import get_school_settings
    settings_dict = get_school_settings(request.user)
    
    dynamic_labels = LABELS.copy()
    if settings_dict:
        for col in ALL_COLUMNS:
            label_key = f"{col}_label"
            if label_key in settings_dict:
                custom_val = settings_dict[label_key]
                if custom_val:
                    dynamic_labels[col] = custom_val

    return render(request, 'reports/builder.html', {
        'page_title': UI_LABELS['report_builder'],
        'labels': dynamic_labels,
        'all_columns': ALL_COLUMNS,
        'templates': templates,
        'loaded_template': loaded_template,
        'ui': UI_LABELS,
    })
