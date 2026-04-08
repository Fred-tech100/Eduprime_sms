"""
EduPrime SMS - Main URL Configuration
Developer: ElgonNova Tech Solutions
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

admin.site.site_header = "EduPrime SMS Administration"
admin.site.site_title = "EduPrime SMS"
admin.site.index_title = "School Management System"

urlpatterns = [
    # Admin
    path('superadmin/', admin.site.urls),

    # Root redirect
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),

    # Auth
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),

    # Dashboard
    path('dashboard/', include('apps.schools.urls', namespace='schools')),

    # Academics
    path('academics/', include('apps.academics.urls', namespace='academics')),

    # Finance
    path('finance/', include('apps.finance.urls', namespace='finance')),

    # Attendance
    path('attendance/', include('apps.attendance.urls', namespace='attendance')),

    # Reports
    path('reports/', include('apps.reports.urls', namespace='reports')),

    # Health
    path('health/', include('apps.health.urls', namespace='health')),

    # Analytics
    path('analytics/', include('apps.analytics.urls', namespace='analytics')),

    # Messaging
    path('messaging/', include('apps.messaging.urls', namespace='messaging')),

    # REST API
    path('api/v1/', include([
        path('accounts/', include('apps.accounts.api_urls')),
        path('academics/', include('apps.academics.api_urls')),
        path('finance/', include('apps.finance.api_urls')),
        path('attendance/', include('apps.attendance.api_urls')),
        path('analytics/', include('apps.analytics.api_urls')),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
