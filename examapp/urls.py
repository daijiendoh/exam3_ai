from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_or_register, name='login_or_register'),
    path('select/', views.select_form, name='select_form'),
    path('answer/<str:series>/', views.answer_form, name='answer_form'),
    path('export/json/', views.export_answers_json, name='export_answers_json'),
    # ↓ 新規追加
    path('export/csv/', views.export_answers_csv, name='export_answers_csv'),
    path('summary/', views.summary_page, name='summary_page'),
    path('summary/<str:series>/', views.series_detail, name='series_detail'),
    path('summary/<str:series>/export.xlsx', views.export_series_excel, name='export_series_excel'),
    path('summary/export/csv/', views.export_answers_csv, name='export_answers_csv'),
    path('summary/export/json/', views.export_answers_json, name='export_answers_json'),
    path('summary/export/all.xlsx', views.export_all_excel, name='export_all_excel'),
    path('logout/', views.user_logout, name='logout'),
]