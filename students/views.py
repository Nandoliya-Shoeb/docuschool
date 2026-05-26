from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Student
from .forms import StudentForm

@login_required
def student_list(request):
    query = request.GET.get('q', '')
    students = Student.objects.all()
    
    if not request.user.is_staff:
        students = students.filter(teacher=request.user)
        
    if query:
        query_filter = (
            Q(name__icontains=query) | 
            Q(gr_no__icontains=query) |
            Q(village__icontains=query)
        )
        if query.isdigit():
            query_filter |= Q(roll_no=int(query))
        students = students.filter(query_filter)
    
    paginator = Paginator(students, 28)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
        
    return render(request, 'students/student_list.html', {
        'students': page_obj,
        'page_obj': page_obj,
        'query': query,
        'total_count': paginator.count,
        'page_title': 'વિદ્યાર્થી યાદી'
    })

@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, teacher=request.user)
        if form.is_valid():
            student = form.save(commit=False)
            student.teacher = request.user
            student.save()
            messages.success(request, 'વિદ્યાર્થી સફળતાપૂર્વક ઉમેરવામાં આવ્યો.')
            return redirect('students:list')
    else:
        form = StudentForm(teacher=request.user)
        
    return render(request, 'students/student_form.html', {
        'form': form,
        'page_title': 'વિદ્યાર્થી ઉમેરો'
    })

@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if not request.user.is_staff and student.teacher != request.user:
        messages.error(request, 'તમે માત્ર તમારા વિદ્યાર્થીઓને જ સુધારી શકો છો.')
        return redirect('students:list')
        
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student, teacher=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'વિદ્યાર્થીની માહિતી સફળતાપૂર્વક સુધારાઈ ગઈ.')
            return redirect('students:list')
    else:
        form = StudentForm(instance=student, teacher=request.user)
        
    return render(request, 'students/student_form.html', {
        'form': form,
        'page_title': 'વિદ્યાર્થી સુધારો',
        'student': student
    })

@login_required
def student_delete(request, pk):
    if request.method != 'POST':
        return redirect('students:list')
    student = get_object_or_404(Student, pk=pk)
    
    if not request.user.is_staff and student.teacher != request.user:
        messages.error(request, 'તમે માત્ર તમારા વિદ્યાર્થીઓને જ કાઢી શકો છો.')
        return redirect('students:list')
        
    student.delete()
    messages.success(request, 'વિદ્યાર્થી સફળતાપૂર્વક કાઢી નાખવામાં આવ્યો.')
    return redirect('students:list')


@login_required
def student_delete_all(request):
    """Remove every student belonging to the logged-in teacher."""
    if request.method != 'POST':
        return redirect('students:list')

    deleted_count, _ = Student.objects.filter(teacher=request.user).delete()
    if deleted_count:
        messages.success(request, f'✅ બધા {deleted_count} વિદ્યાર્થી કાઢી નાખ્યા. યાદી ખાલી છે.')
    else:
        messages.info(request, 'યાદી પહેલેથી ખાલી છે.')
    return redirect('students:list')


@login_required
def student_import(request):
    if request.method == 'POST':
        uploaded_file = request.FILES.get('excel_file')
        if not uploaded_file:
            messages.error(request, 'કૃપા કરીને એક ફાઈલ પસંદ કરો.')
            return redirect('students:import')

        file_name = uploaded_file.name.lower()
        if not (file_name.endswith('.xlsx') or file_name.endswith('.docx') or file_name.endswith('.pdf')):
            messages.error(request, 'માત્ર .xlsx, .docx, અથવા .pdf ફાઈલો જ માન્ય છે.')
            return redirect('students:import')

        try:
            from reports.utils import get_school_settings
            from .import_utils import (
                build_import_aliases,
                extract_rows_from_upload,
                import_students_from_rows,
            )

            rows = extract_rows_from_upload(uploaded_file, file_name)
            if not rows or len(rows) < 2:
                messages.error(request, 'ફાઈલ ખાલી છે અથવા કોઈ ટેબલ મળ્યું નહીં.')
                return redirect('students:import')

            settings_dict = get_school_settings(request.user)
            aliases = build_import_aliases(settings_dict)

            try:
                added, removed, skipped, mapped_fields, fields_saved = import_students_from_rows(
                    rows, request.user, aliases
                )
            except ValueError as exc:
                if str(exc) == 'HEADER_NOT_FOUND':
                    from .import_utils import detect_column_mapping
                    hint = ' | '.join(str(h) for h in rows[0] if str(h).strip())[:150]
                    for row in rows[1:8]:
                        _, trial = detect_column_mapping([row], aliases, max_scan=1)
                        if 'name' in trial.values():
                            hint = ' | '.join(str(h) for h in row if str(h).strip())[:150]
                            break
                    messages.error(request,
                        f'કૉલમ ઓળખ ન થઈ. ફાઈલ હેડર: "{hint}". '
                        f'સેટિંગમાં નામ ફાઈલ જેવું રાખો (વિદ્યાર્થીનું નામ, રો.નં, જન્મ તા.).')
                    return redirect('students:import')
                if str(exc) == 'NO_DATA_ROWS':
                    messages.error(request,
                        'ફાઈલમાં નામ ભરેલી કોઈ પંક્તિ નથી. પાછલો ડેટા સાચવ્યો છે.')
                    return redirect('students:import')
                raise

            msg = f'✅ યાદી બદલાઈ: પાછલા {removed} કાઢ્યા, ફાઈલથી {added} ઉમેરાયા.'
            if skipped:
                msg += f' ({skipped} ખાલી પંક્તિ છોડી)'
            from .import_utils import IMPORT_FIELD_LABELS
            for field_key, guj_label in IMPORT_FIELD_LABELS.items():
                if field_key not in mapped_fields:
                    continue
                count = fields_saved.get(field_key, 0)
                if count:
                    msg += f' {guj_label}: {count}.'
                else:
                    messages.warning(
                        request,
                        f'{guj_label} કૉલમ ખાલી છે — Excel માં ડેટા ભરેલો છે? ફરી upload કરો.'
                    )
            messages.success(request, msg)
            return redirect('students:list')

        except Exception as e:
            messages.error(request, f'ભૂલ આવી: {str(e)}')
            return redirect('students:import')

    return render(request, 'students/import.html', {
        'page_title': 'ફાઈલ અપલોડ કરો'
    })


@login_required
def download_import_template(request):
    import openpyxl
    from django.http import HttpResponse
    from reports.utils import get_school_settings
    from reports.gujarati_labels import ALL_COLUMNS, LABELS
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Students"
    
    settings_dict = get_school_settings(request.user)
    
    headers = []
    for col in ALL_COLUMNS:
        lbl = LABELS.get(col, col)
        label_key = f"{col}_label"
        if settings_dict and settings_dict.get(label_key):
            lbl = settings_dict[label_key]
        headers.append(lbl)
        
    ws.append(headers)
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="student_import_template.xlsx"'
    wb.save(response)
    return response
