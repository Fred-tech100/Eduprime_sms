from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    path('', views.finance_dashboard, name='dashboard'),
    path('payments/', views.payments_list, name='payments_list'),
    path('payments/record/', views.record_payment, name='record_payment'),
    path('fee-structures/', views.fee_structures, name='fee_structures'),
    path('student/<int:student_id>/account/', views.student_account, name='student_account'),
]
