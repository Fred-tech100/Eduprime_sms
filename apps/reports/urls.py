from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.report_cards_list, name='list'),
    path('generate/<int:student_id>/', views.generate_report_card, name='generate'),
    path('bulk-generate/', views.bulk_generate, name='bulk_generate'),
    path('download/<str:report_id>/', views.download_report_card, name='download'),
    path('verify/<str:report_id>/', views.verify_report_card, name='verify'),
]
