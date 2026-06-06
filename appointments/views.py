from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from datetime import timedelta
from .models import Doctor, Schedule, Patient, AppointmentRecord, ElectronicMedicalCard, MedicalProtocol, MedicalConclusion
from .utils import generate_verification_code, SMS_Gateway

# ===== ВСПОМОГАТЕЛЬНЫЕ =====
def redirect_to_schedule(request):
    return redirect('doctor_schedule')

def emc_redirect(request):
    return redirect('doctor_appointments')

# ===== СТРАНИЦА РАСПИСАНИЯ (ВРАЧ) =====
def doctor_schedule_view(request):
    doctor = Doctor.objects.first()
    today = timezone.now().date()
    schedule = Schedule.objects.filter(doctor=doctor, date=today).order_by('time_start')
    return render(request, 'appointments/doctor_schedule.html', {'schedule': schedule})

# ===== СТРАНИЦА ЗАПИСЕЙ (ПАЦИЕНТ) =====
def patient_appointments_view(request):
    active_records = []
    phone = None
    free_slots = Schedule.objects.filter(status='free', date__gte=timezone.now().date()).select_related('doctor')
    
    if request.method == 'POST':
        phone = request.POST.get('phone')
        if phone:
            active_records = AppointmentRecord.objects.filter(
                patient__phone=phone,
                is_confirmed=True,
                slot__date__gte=timezone.now().date()
            ).select_related('patient', 'slot__doctor')
    
    return render(request, 'appointments/patient_appointments.html', {
        'active_records': active_records,
        'free_slots': free_slots,
        'phone': phone
    })

# ===== СТРАНИЦА ЗАПИСЕЙ (ВРАЧ) =====
def doctor_appointments_view(request):
    today = timezone.now().date()
    appointments = AppointmentRecord.objects.filter(
        is_confirmed=True,
        slot__date=today
    ).select_related('patient', 'slot__doctor')
    return render(request, 'appointments/doctor_appointments.html', {
        'appointments': appointments,
        'today': today
    })

# ===== ФОРМА ВВОДА ДАННЫХ ПАЦИЕНТА =====
def patient_data_form_view(request, slot_id):
    slot = get_object_or_404(Schedule, id=slot_id)
    
    if slot.status != 'free':
        return render(request, 'appointments/error.html', {'message': 'Этот слот уже занят'})
    
    if request.method == 'POST':
        slot.refresh_from_db()
        if slot.status != 'free':
            return render(request, 'appointments/error.html', {'message': 'Этот слот уже занят'})
        
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        sport_type = request.POST.get('sport_type')
        
        patient, created = Patient.objects.get_or_create(
            phone=phone,
            defaults={'full_name': full_name, 'sport_type': sport_type}
        )
        if not created:
            patient.full_name = full_name
            patient.sport_type = sport_type
            patient.save()
        
        code = generate_verification_code()
        code_expires_at = timezone.now() + timedelta(minutes=5)
        
        appointment = AppointmentRecord.objects.create(
            patient=patient,
            slot=slot,
            is_confirmed=False,
            verification_code=code,
            code_expires_at=code_expires_at
        )
        
        slot.status = 'blocked_temp'
        slot.save()
        
        SMS_Gateway.send(phone, code)
        request.session['pending_appointment_id'] = appointment.id
        
        return redirect('confirmation')
    
    return render(request, 'appointments/patient_data_form.html', {'slot': slot})

# ===== СТРАНИЦА ПОДТВЕРЖДЕНИЯ ЗАПИСИ =====
def confirmation_view(request):
    appointment_id = request.session.get('pending_appointment_id')
    if not appointment_id:
        return redirect('patient_appointments')
    
    appointment = get_object_or_404(AppointmentRecord, id=appointment_id)
    slot = appointment.slot
    
    if appointment.code_expires_at and timezone.now() > appointment.code_expires_at:
        slot.status = 'free'
        slot.save()
        appointment.delete()
        del request.session['pending_appointment_id']
        return render(request, 'appointments/error.html', {'message': 'Время ввода кода истекло'})
    
    if request.method == 'POST':
        entered_code = request.POST.get('code')
        if entered_code == appointment.verification_code:
            appointment.is_confirmed = True
            appointment.save()
            slot.status = 'busy'
            slot.patient = appointment.patient
            slot.save()
            ElectronicMedicalCard.objects.get_or_create(patient=appointment.patient)
            del request.session['pending_appointment_id']
            return redirect('success', appointment_id=appointment.id)
        else:
            return render(request, 'appointments/confirmation.html', {
                'appointment': appointment,
                'slot': slot,
                'error': 'Неверный код'
            })
    
    return render(request, 'appointments/confirmation.html', {'appointment': appointment, 'slot': slot})

# ===== СТРАНИЦА ОТМЕНЫ ЗАПИСИ =====
def cancel_appointment_view(request, appointment_id):
    appointment = get_object_or_404(AppointmentRecord, id=appointment_id, is_confirmed=True)
    
    if request.method == 'POST':
        slot = appointment.slot
        slot.status = 'free'
        slot.patient = None
        slot.save()
        appointment.delete()
        return redirect('patient_appointments')
    
    return render(request, 'appointments/cancel_confirm.html', {
        'appointment': appointment,
        'slot': appointment.slot
    })

# ===== СТРАНИЦА ВЫБОРА НОВОГО СЛОТА (ПЕРЕНОС) =====
def transfer_select_slot_view(request, appointment_id):
    appointment = get_object_or_404(AppointmentRecord, id=appointment_id, is_confirmed=True)
    old_slot = appointment.slot
    free_slots = Schedule.objects.filter(
        status='free',
        date__gte=timezone.now().date(),
        doctor=old_slot.doctor
    ).exclude(id=old_slot.id).order_by('date', 'time_start')
    
    if request.method == 'POST':
        new_slot_id = request.POST.get('new_slot_id')
        if new_slot_id:
            new_slot = get_object_or_404(Schedule, id=new_slot_id, status='free')
            request.session['transfer_appointment_id'] = appointment.id
            request.session['transfer_new_slot_id'] = new_slot.id
            return redirect('transfer_confirm')
    
    return render(request, 'appointments/transfer_select_slot.html', {
        'appointment': appointment,
        'old_slot': old_slot,
        'free_slots': free_slots
    })

# ===== СТРАНИЦА ПОДТВЕРЖДЕНИЯ ПЕРЕНОСА =====
def transfer_confirm_view(request):
    appointment_id = request.session.get('transfer_appointment_id')
    new_slot_id = request.session.get('transfer_new_slot_id')
    
    if not appointment_id or not new_slot_id:
        return redirect('patient_appointments')
    
    appointment = get_object_or_404(AppointmentRecord, id=appointment_id)
    new_slot = get_object_or_404(Schedule, id=new_slot_id)
    
    if request.method == 'POST':
        old_slot = appointment.slot
        old_slot.status = 'free'
        old_slot.patient = None
        old_slot.save()
        
        appointment.slot = new_slot
        appointment.save()
        
        new_slot.status = 'busy'
        new_slot.patient = appointment.patient
        new_slot.save()
        
        request.session.pop('transfer_appointment_id', None)
        request.session.pop('transfer_new_slot_id', None)
        
        return redirect('patient_appointments')
    
    return render(request, 'appointments/transfer_confirm.html', {
        'appointment': appointment,
        'old_slot': appointment.slot,
        'new_slot': new_slot
    })

# ===== СТРАНИЦА ЭМК =====
def emc_view(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    card, created = ElectronicMedicalCard.objects.get_or_create(patient=patient)
    protocols = MedicalProtocol.objects.filter(card=card).select_related('doctor', 'conclusion').order_by('-date')
    return render(request, 'appointments/emc.html', {
        'patient': patient,
        'card': card,
        'protocols': protocols
    })

# ===== СТРАНИЦА ПРОТОКОЛА =====
def protocol_form_view(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    card, created = ElectronicMedicalCard.objects.get_or_create(patient=patient)
    
    if request.method == 'POST':
        complaints = request.POST.get('complaints')
        anamnesis = request.POST.get('anamnesis')
        diagnosis = request.POST.get('diagnosis')
        doctor = Doctor.objects.first()
        
        if not complaints or not anamnesis or not diagnosis:
            return render(request, 'appointments/protocol_form.html', {
                'patient': patient,
                'error': 'Все поля обязательны для заполнения'
            })
        
        protocol = MedicalProtocol.objects.create(
            card=card,
            doctor=doctor,
            complaints=complaints,
            anamnesis=anamnesis,
            diagnosis=diagnosis
        )
        return redirect('determine_status', protocol_id=protocol.id)
    
    return render(request, 'appointments/protocol_form.html', {'patient': patient})

# ===== СТРАНИЦА ОПРЕДЕЛЕНИЯ СТАТУСА ДОПУСКА =====
def determine_status_view(request, protocol_id):
    protocol = get_object_or_404(MedicalProtocol, id=protocol_id)
    patient = protocol.card.patient
    
    if request.method == 'POST':
        status = request.POST.get('status')
        return redirect('create_conclusion', protocol_id=protocol.id, status=status)
    
    return render(request, 'appointments/determine_status.html', {
        'protocol': protocol,
        'patient': patient
    })

# ===== СТРАНИЦА ФОРМИРОВАНИЯ ЗАКЛЮЧЕНИЯ =====
def create_conclusion_view(request, protocol_id, status):
    from datetime import date, timedelta
    
    protocol = get_object_or_404(MedicalProtocol, id=protocol_id)
    patient = protocol.card.patient
    
    valid_until = date.today() + timedelta(days=365) if status == 'admitted' else None
    
    if request.method == 'POST':
        result = request.POST.get('result')
        valid_until = date.today() + timedelta(days=365) if result == 'admitted' else None
        
        conclusion = MedicalConclusion.objects.create(
            protocol=protocol,
            result=result,
            valid_until=valid_until,
            full_text=f"Медицинское заключение\nПациент: {patient.full_name}\nВид спорта: {patient.sport_type}\nДиагноз: {protocol.diagnosis}\nРезультат: {'Допущен' if result == 'admitted' else 'Не допущен'}\nСрок действия: {valid_until.strftime('%d.%m.%Y') if valid_until else 'Не установлен'}"
        )
        return redirect('view_conclusion', conclusion_id=conclusion.id)
    
    return render(request, 'appointments/create_conclusion.html', {
        'patient': patient,
        'protocol': protocol,
        'status': status,
        'valid_until': valid_until
    })

# ===== СТРАНИЦА ПРОСМОТРА ЗАКЛЮЧЕНИЯ =====
def view_conclusion_view(request, conclusion_id):
    conclusion = get_object_or_404(MedicalConclusion, id=conclusion_id)
    return render(request, 'appointments/view_conclusion.html', {
        'conclusion': conclusion,
        'patient': conclusion.protocol.card.patient,
        'protocol': conclusion.protocol
    })

# ===== СТРАНИЦА ЗАКЛЮЧЕНИЙ (СПИСОК) =====
def conclusions_list_view(request):
    conclusions = MedicalConclusion.objects.all().select_related('protocol__card__patient').order_by('-issued_date')
    return render(request, 'appointments/conclusions_list.html', {'conclusions': conclusions})

# ===== УСПЕШНАЯ ЗАПИСЬ =====
def success_view(request, appointment_id):
    appointment = get_object_or_404(AppointmentRecord, id=appointment_id)
    return render(request, 'appointments/success.html', {
        'appointment': appointment,
        'slot': appointment.slot
    })