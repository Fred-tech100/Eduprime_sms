from django.urls import path
from . import views

app_name = 'health'

urlpatterns = [
    path('', views.health_dashboard, name='dashboard'),
    path('records/', views.health_records_list, name='records_list'),
    path('records/student/<int:student_id>/', views.student_health_record, name='student_record'),
    path('sick-bay/', views.sick_bay_log, name='sick_bay_log'),
]