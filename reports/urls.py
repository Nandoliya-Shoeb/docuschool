from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('builder/', views.report_builder, name='builder'),
]
