import pytest
from django.contrib.auth.models import User
from appointments.models import Doctor, Patient, ElectronicMedicalCard, MedicalProtocol

@pytest.mark.django_db
def test_create_medical_protocol():
    """Создание протокола осмотра врача"""
    
    # Создаём врача
    user = User.objects.create_user(username="doctor_test", password="123")
    doctor = Doctor.objects.create(user=user, specialization="Терапевт")
    
    # Создаём пациента и ЭМК
    patient = Patient.objects.create(
        full_name="Тестов Тест Тестович",
        phone="+7 999 123-45-67",
        sport_type="Футбол"
    )
    medical_card = ElectronicMedicalCard.objects.create(patient=patient)
    
    # Входные данные
    complaints = "Головная боль, слабость"
    anamnesis = "Травма колена 2 года назад"
    diagnosis = "Здоров"
    
    # Создаём протокол осмотра
    protocol = MedicalProtocol.objects.create(
        card=medical_card,
        doctor=doctor,
        complaints=complaints,
        anamnesis=anamnesis,
        diagnosis=diagnosis
    )
    
    # Проверки
    assert protocol.id is not None
    assert MedicalProtocol.objects.count() == 1
    assert protocol.card == medical_card
    assert protocol.complaints == complaints
    assert protocol.anamnesis == anamnesis
    assert protocol.diagnosis == diagnosis
    assert protocol.doctor == doctor
    
    print("\n✅ Тест пройден: протокол осмотра создан и сохранён в БД")