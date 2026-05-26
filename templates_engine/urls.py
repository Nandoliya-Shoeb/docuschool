from django.urls import path
from . import views

app_name = 'templates_engine'

urlpatterns = [
    path('delete/<int:pk>/', views.delete_template, name='delete'),
]
