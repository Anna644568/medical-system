from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField('Специализация', max_length=200)
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.specialization})"

class Schedule(models.Model):
    STATUS_CHOICES = [
        ('free', 'Свободно'),
        ('blocked_temp', 'Временно заблокировано'),
        ('busy', 'Занято'),
    ]
    
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField('Дата приема')
    time_start = models.TimeField('Время начала')
    time_end = models.TimeField('Время окончания')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='free')
    patient = models.ForeignKey('Patient', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.doctor} - {self.date} {self.time_start}"

class Patient(models.Model):
    full_name = models.CharField('ФИО', max_length=255)
    phone = models.CharField('Телефон', max_length=20, unique=True)
    sport_type = models.CharField('Вид спорта', max_length=100)
    
    def __str__(self):
        return self.full_name

class AppointmentRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    slot = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    is_confirmed = models.BooleanField('Подтверждена', default=False)
    verification_code = models.CharField('Код подтверждения', max_length=10, null=True, blank=True)
    code_expires_at = models.DateTimeField('Срок действия кода', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.patient} -> {self.slot}"

class ElectronicMedicalCard(models.Model):
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Карта {self.patient.full_name}"

class MedicalProtocol(models.Model):
    card = models.ForeignKey(ElectronicMedicalCard, on_delete=models.CASCADE, related_name='protocols')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    complaints = models.TextField('Жалобы')
    anamnesis = models.TextField('Анамнез (история травм)')
    diagnosis = models.TextField('Диагноз')
    
    def __str__(self):
        return f"Осмотр {self.card.patient.full_name} от {self.date}"

class MedicalConclusion(models.Model):
    RESULT_CHOICES = [
        ('admitted', 'Допущен'),
        ('not_admitted', 'Не допущен'),
    ]
    
    protocol = models.OneToOneField(MedicalProtocol, on_delete=models.CASCADE, related_name='conclusion')
    result = models.CharField('Результат', max_length=20, choices=RESULT_CHOICES)
    issued_date = models.DateField('Дата выдачи', default=timezone.now)
    valid_until = models.DateField('Срок действия', null=True, blank=True)
    full_text = models.TextField('Текст заключения')
    
    def __str__(self):
        return f"Заключение {self.protocol.card.patient.full_name} - {self.get_result_display()}"
    