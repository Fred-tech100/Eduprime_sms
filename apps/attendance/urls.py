from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_dashboard, name='dashboard'),
    path('mark/<int:stream_id>/', views.mark_attendance, name='mark_attendance'),
    path('report/', views.attendance_report, name='report'),
]
