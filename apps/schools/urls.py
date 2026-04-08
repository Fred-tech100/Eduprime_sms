from django.urls import path
from . import views

app_name = 'schools'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('super-admin/', views.super_admin_dashboard, name='super_admin_dashboard'),
    path('super-admin/create-school/', views.create_school, name='create_school'),
    path('super-admin/switch/<int:school_id>/', views.switch_school, name='switch_school'),
    path('settings/', views.school_settings, name='settings'),
    path('announcements/', views.announcements_list, name='announcements'),
]
