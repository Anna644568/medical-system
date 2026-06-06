from django.urls import path
from . import views

urlpatterns = [
    # ===== НАВИГАЦИОННАЯ ПАНЕЛЬ =====
    path('', views.redirect_to_schedule, name='home'),
    path('schedule/', views.doctor_schedule_view, name='schedule'),
    path('appointments/', views.patient_appointments_view, name='appointments'),
    path('emc/', views.emc_redirect, name='emc'),
    path('conclusions/', views.conclusions_list_view, name='conclusions'),
    
    # ===== СТРАНИЦА РАСПИСАНИЯ (ВРАЧ) =====
    path('doctor/schedule/', views.doctor_schedule_view, name='doctor_schedule'),
    
    # ===== СТРАНИЦА ЗАПИСЕЙ (ПАЦИЕНТ) =====
    path('patient/appointments/', views.patient_appointments_view, name='patient_appointments'),
    
    # ===== СТРАНИЦА ЗАПИСЕЙ (ВРАЧ) =====
    path('doctor/appointments/', views.doctor_appointments_view, name='doctor_appointments'),
    
    # ===== ФОРМА ВВОДА ДАННЫХ ПАЦИЕНТА =====
    path('patient/data/<int:slot_id>/', views.patient_data_form_view, name='patient_data_form'),
    
    # ===== СТРАНИЦА ПОДТВЕРЖДЕНИЯ ЗАПИСИ =====
    path('confirm/', views.confirmation_view, name='confirmation'),
    
    # ===== СТРАНИЦА ОТМЕНЫ ЗАПИСИ =====
    path('cancel/<int:appointment_id>/', views.cancel_appointment_view, name='cancel_appointment'),
    
    # ===== СТРАНИЦА ВЫБОРА НОВОГО СЛОТА (ПЕРЕНОС) =====
    path('transfer/select/<int:appointment_id>/', views.transfer_select_slot_view, name='transfer_select_slot'),
    
    # ===== СТРАНИЦА ПОДТВЕРЖДЕНИЯ ПЕРЕНОСА =====
    path('transfer/confirm/', views.transfer_confirm_view, name='transfer_confirm'),
    
    # ===== СТРАНИЦА ЭМК =====
    path('doctor/emc/<int:patient_id>/', views.emc_view, name='doctor_emc'),
    
    # ===== СТРАНИЦА ПРОТОКОЛА =====
    path('doctor/protocol/<int:patient_id>/', views.protocol_form_view, name='protocol_form'),
    
    # ===== СТРАНИЦА ОПРЕДЕЛЕНИЯ СТАТУСА ДОПУСКА =====
    path('doctor/determine-status/<int:protocol_id>/', views.determine_status_view, name='determine_status'),
    
    # ===== СТРАНИЦА ФОРМИРОВАНИЯ ЗАКЛЮЧЕНИЯ =====
    path('doctor/create-conclusion/<int:protocol_id>/<str:status>/', views.create_conclusion_view, name='create_conclusion'),
    
    # ===== СТРАНИЦА ПРОСМОТРА ЗАКЛЮЧЕНИЯ =====
    path('doctor/view-conclusion/<int:conclusion_id>/', views.view_conclusion_view, name='view_conclusion'),
    
    # ===== УСПЕШНАЯ ЗАПИСЬ =====
    path('success/<int:appointment_id>/', views.success_view, name='success'),
]

def redirect_to_schedule(request):
    return redirect('doctor_schedule')

def emc_redirect(request):
    return redirect('doctor_appointments')