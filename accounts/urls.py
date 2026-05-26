# s:\school\accounts\urls.py
"""
Accounts app URL configuration — Login / Logout / Dashboard / Password Reset
"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Unified Login
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.teacher_register_view, name='register'),
    path('register/verify-otp/', views.signup_verify_otp_view, name='signup_verify_otp'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Redirect old separate login paths to unified login
    path('admin/login/', views.login_view, name='admin_login'),
    path('teacher/login/', views.login_view, name='teacher_login'),
    path('teacher/register/', views.teacher_register_view, name='teacher_register'),
    
    # Password reset paths
    path('password-reset/', views.password_reset_view, name='password_reset'),
    path('password-reset/done/', views.password_reset_done_view, name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', views.password_reset_confirm_view, name='password_reset_confirm'),
    path('password-reset/complete/', views.password_reset_complete_view, name='password_reset_complete'),
]

