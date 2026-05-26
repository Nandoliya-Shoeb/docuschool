from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('', views.student_list, name='list'),
    path('import/', views.student_import, name='import'),
    path('import/template/', views.download_import_template, name='import_template'),
    path('delete-all/', views.student_delete_all, name='delete_all'),
    path('add/', views.student_create, name='add'),
    path('<int:pk>/edit/', views.student_edit, name='edit'),
    path('<int:pk>/delete/', views.student_delete, name='delete'),
]
