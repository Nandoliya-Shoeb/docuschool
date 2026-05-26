from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SchoolSettingsForm
from .utils import get_or_create_school_settings

@login_required
def settings_view(request):
    settings_obj = get_or_create_school_settings(request.user)
    if request.method == 'POST':
        form = SchoolSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.teacher = request.user
            obj.save()
            messages.success(request, 'સેટિંગ્સ સફળતાપૂર્વક સચવાઈ ગયા.')
            return redirect('settings_app:index')
    else:
        form = SchoolSettingsForm(instance=settings_obj)
        
    return render(request, 'settings_app/settings_form.html', {
        'form': form,
        'page_title': 'શાળા સેટિંગ'
    })

@login_required
def update_academic_year(request):
    """
    Quickly updates only the academic year from the modal popup.
    """
    if request.method == 'POST':
        academic_year = request.POST.get('academic_year', '').strip()
        if academic_year:
            settings_obj = get_or_create_school_settings(request.user)
            if settings_obj:
                settings_obj.academic_year = academic_year
                settings_obj.save()
            messages.success(request, f'શૈક્ષણિક વર્ષ સફળતાપૂર્વક બદલાઈને {academic_year} થઈ ગયું.')
        else:
            messages.error(request, 'કૃપા કરીને સાચું શૈક્ષણિક વર્ષ લખો.')
            
    from django.utils.http import url_has_allowed_host_and_scheme
    referer = request.META.get('HTTP_REFERER')
    if referer and url_has_allowed_host_and_scheme(
        url=referer,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(referer)
    return redirect('dashboard')
