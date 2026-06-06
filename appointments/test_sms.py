import pytest
from django.test import Client
from django.utils import timezone
from datetime import datetime
from appointments.models import Doctor, Schedule
from appointments.utils import SMS_Gateway

@pytest.fixture
def client():
    """Клиент для тестирования"""
    return Client()

@pytest.fixture
def doctor(db):
    """Создаём врача"""
    from django.contrib.auth.models import User
    user = User.objects.create_user(username='doctor', password='123')
    return Doctor.objects.create(user=user, specialization='Терапевт')

@pytest.fixture
def free_slot(db, doctor):
    """Создаём свободный слот"""
    today = timezone.now().date()
    slot = Schedule.objects.create(
        doctor=doctor,
        date=today,
        time_start=datetime.now().time().replace(hour=9, minute=0),
        time_end=datetime.now().time().replace(hour=9, minute=30),
        status='free'
    )
    return slot

@pytest.mark.django_db
def test_send_verification_code(client, free_slot):
    """
    Проверка отправки кода подтверждения
    """
    # Переменная для отслеживания вызова SMS_Gateway
    sms_sent = False
    
    # Подменяем метод отправки SMS
    original_send = SMS_Gateway.send
    
    def mock_send(phone, code):
        nonlocal sms_sent
        sms_sent = True
        return True
    
    SMS_Gateway.send = staticmethod(mock_send)
    
    try:
        # Отправляем POST-запрос с данными пациента
        response = client.post(f'/patient/data/{free_slot.id}/', {
            'full_name': 'Тест Тестов',
            'phone': '+7 999 123-45-67',
            'sport_type': 'Футбол'
        })
        
        # Проверяем, что SMS был отправлен
        assert sms_sent is True, "SMS-код не был отправлен"
        
        print("\n SMS-код отправлен")
        
    finally:
        # Восстанавливаем оригинальный метод
        SMS_Gateway.send = original_send