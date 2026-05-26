from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ReportTemplate

@login_required
def delete_template(request, pk):
    if request.method != 'POST':
        return redirect('reports:builder')
    template = get_object_or_404(ReportTemplate, pk=pk, teacher=request.user)
    template.delete()
    messages.success(request, 'ટેમ્પ્લેટ કાઢી નાખવામાં આવ્યું.')
    return redirect('reports:builder')
