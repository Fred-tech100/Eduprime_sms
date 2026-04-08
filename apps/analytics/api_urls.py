from django.urls import path
from . import views

urlpatterns = [
    path('academic-performance/', views.api_academic_performance, name='api_academic_performance'),
    path('fee-collection/', views.api_fee_collection, name='api_fee_collection'),
    path('attendance-trend/', views.api_attendance_trend, name='api_attendance_trend'),
    path('division-distribution/', views.api_division_distribution, name='api_division_distribution'),
    path('top-students/', views.api_top_students, name='api_top_students'),
    path('system-overview/', views.api_system_overview, name='api_system_overview'),
]
