# s:\school\school_automation\urls.py
"""
School Automation — Root URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from accounts import views as acc_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('login/',   acc_views.login_view,  name='login'),
    path('logout/',  acc_views.logout_view, name='logout'),
    path('accounts/', include('accounts.urls', namespace='accounts')),

    # Dashboards
    path('dashboard/',       acc_views.dashboard,       name='dashboard'),
    path('admin-dashboard/', acc_views.admin_dashboard, name='admin_dashboard'),

    # Redirect root (middleware sends guests to login)
    path('', acc_views.home_redirect, name='home'),

    # App URLs — activated in Phase 1+
    path('students/',    include('students.urls')),
    path('reports/',     include('reports.urls')),
    path('settings/',    include('settings_app.urls')),
    path('templates/',   include('templates_engine.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
