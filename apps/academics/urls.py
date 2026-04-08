from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    path('students/', views.students_list, name='students_list'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('teachers/', views.teachers_list, name='teachers_list'),
    path('teachers/add/', views.add_teacher, name='add_teacher'),
    path('exams/', views.exams_list, name='exams_list'),
    path('exams/<int:exam_id>/enter-results/', views.enter_results, name='enter_results'),
    path('exams/<int:exam_id>/results/', views.results_view, name='results_view'),
    path('streams/', views.streams_list, name='streams_list'),
    path('subjects/', views.subjects_list, name='subjects_list'),
    path('timetable/', views.timetable_view, name='timetable'),
]