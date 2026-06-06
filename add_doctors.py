import os
import django
from datetime import date, time, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_system.settings')
django.setup()

from django.contrib.auth.models import User
from appointments.models import Doctor, ScheduleSlot

# Список врачей с реальными медицинскими специализациями (по несколько на каждую)
doctors_data = [
    # Терапевты
    {'username': 'ivanov_terapevt', 'first_name': 'Иван', 'last_name': 'Иванов', 'specialization': 'Терапевт', 'password': 'doctor123'},
    {'username': 'petrova_terapevt', 'first_name': 'Мария', 'last_name': 'Петрова', 'specialization': 'Терапевт', 'password': 'doctor123'},
    {'username': 'sidorov_terapevt', 'first_name': 'Алексей', 'last_name': 'Сидоров', 'specialization': 'Терапевт', 'password': 'doctor123'},
    
    # Хирурги
    {'username': 'petrov_hirurg', 'first_name': 'Пётр', 'last_name': 'Петров', 'specialization': 'Хирург', 'password': 'doctor123'},
    {'username': 'kozlov_hirurg', 'first_name': 'Михаил', 'last_name': 'Козлов', 'specialization': 'Хирург', 'password': 'doctor123'},
    
    # Кардиологи
    {'username': 'sidorova_kardiolog', 'first_name': 'Анна', 'last_name': 'Сидорова', 'specialization': 'Кардиолог', 'password': 'doctor123'},
    {'username': 'morozova_kardiolog', 'first_name': 'Елена', 'last_name': 'Морозова', 'specialization': 'Кардиолог', 'password': 'doctor123'},
    
    # Неврологи
    {'username': 'kozlov_nevrolog', 'first_name': 'Михаил', 'last_name': 'Козлов', 'specialization': 'Невролог', 'password': 'doctor123'},
    {'username': 'sokolova_nevrolog', 'first_name': 'Ирина', 'last_name': 'Соколова', 'specialization': 'Невролог', 'password': 'doctor123'},
    {'username': 'vasiliev_nevrolog', 'first_name': 'Андрей', 'last_name': 'Васильев', 'specialization': 'Невролог', 'password': 'doctor123'},
    
    # Травматологи
    {'username': 'morozova_travmatolog', 'first_name': 'Елена', 'last_name': 'Морозова', 'specialization': 'Травматолог', 'password': 'doctor123'},
    {'username': 'popov_travmatolog', 'first_name': 'Дмитрий', 'last_name': 'Попов', 'specialization': 'Травматолог', 'password': 'doctor123'},
    
    # Офтальмологи
    {'username': 'sokolov_oftalmolog', 'first_name': 'Андрей', 'last_name': 'Соколов', 'specialization': 'Офтальмолог', 'password': 'doctor123'},
    {'username': 'nikolaeva_oftalmolog', 'first_name': 'Татьяна', 'last_name': 'Николаева', 'specialization': 'Офтальмолог', 'password': 'doctor123'},
    
    # Отоларингологи (ЛОР)
    {'username': 'vasilieva_lor', 'first_name': 'Ольга', 'last_name': 'Васильева', 'specialization': 'Отоларинголог (ЛОР)', 'password': 'doctor123'},
    {'username': 'smirnov_lor', 'first_name': 'Сергей', 'last_name': 'Смирнов', 'specialization': 'Отоларинголог (ЛОР)', 'password': 'doctor123'},
    
    # Рентгенологи
    {'username': 'popov_rentgenolog', 'first_name': 'Дмитрий', 'last_name': 'Попов', 'specialization': 'Рентгенолог', 'password': 'doctor123'},
    {'username': 'fedotova_rentgenolog', 'first_name': 'Екатерина', 'last_name': 'Федотова', 'specialization': 'Рентгенолог', 'password': 'doctor123'},
    
    # Физиотерапевты
    {'username': 'nikolaeva_fizioterapevt', 'first_name': 'Татьяна', 'last_name': 'Николаева', 'specialization': 'Физиотерапевт', 'password': 'doctor123'},
    {'username': 'orlov_fizioterapevt', 'first_name': 'Владимир', 'last_name': 'Орлов', 'specialization': 'Физиотерапевт', 'password': 'doctor123'},
    
    # Эндокринологи
    {'username': 'smirnov_endokrinolog', 'first_name': 'Сергей', 'last_name': 'Смирнов', 'specialization': 'Эндокринолог', 'password': 'doctor123'},
    {'username': 'vorobyeva_endokrinolog', 'first_name': 'Наталья', 'last_name': 'Воробьева', 'specialization': 'Эндокринолог', 'password': 'doctor123'},
    
    # Педиатры
    {'username': 'zueva_pediatr', 'first_name': 'Марина', 'last_name': 'Зуева', 'specialization': 'Педиатр', 'password': 'doctor123'},
    {'username': 'kuznetsov_pediatr', 'first_name': 'Александр', 'last_name': 'Кузнецов', 'specialization': 'Педиатр', 'password': 'doctor123'},
    
    # Стоматологи
    {'username': 'volkov_stomatolog', 'first_name': 'Игорь', 'last_name': 'Волков', 'specialization': 'Стоматолог', 'password': 'doctor123'},
    {'username': 'medvedeva_stomatolog', 'first_name': 'Оксана', 'last_name': 'Медведева', 'specialization': 'Стоматолог', 'password': 'doctor123'},
    
    # Гинекологи
    {'username': 'gromova_ginekolog', 'first_name': 'Ольга', 'last_name': 'Громова', 'specialization': 'Гинеколог', 'password': 'doctor123'},
]

created_doctors = []

print('👨‍⚕️ Добавление врачей...')
print('=' * 50)

for doctor_data in doctors_data:
    # Создаём пользователя
    user, created = User.objects.get_or_create(
        username=doctor_data['username'],
        defaults={
            'first_name': doctor_data['first_name'],
            'last_name': doctor_data['last_name']
        }
    )
    if created:
        user.set_password(doctor_data['password'])
        user.save()
        print(f'✅ Создан пользователь: {doctor_data["username"]}')
    
    # Создаём профиль врача
    doctor, created = Doctor.objects.get_or_create(
        user=user,
        defaults={'specialization': doctor_data['specialization']}
    )
    if created:
        print(f'✅ Создан врач: {doctor.user.get_full_name()} — {doctor.specialization}')
        created_doctors.append(doctor)
    else:
        print(f'⚠️ Врач уже существует: {doctor.user.get_full_name()} — {doctor.specialization}')
        created_doctors.append(doctor)

print('=' * 50)

# Очищаем старые слоты (опционально)
print('\n🗑️ Очищаем старые слоты расписания...')
deleted_count, _ = ScheduleSlot.objects.all().delete()
print(f'   Удалено слотов: {deleted_count}')

# Создаём расписание на 7 дней вперёд для каждого врача
start_date = date.today()
days_ahead = 7
time_slots = [
    ('09:00', '09:30'),
    ('09:30', '10:00'),
    ('10:00', '10:30'),
    ('10:30', '11:00'),
    ('11:00', '11:30'),
    ('11:30', '12:00'),
    ('13:00', '13:30'),
    ('13:30', '14:00'),
    ('14:00', '14:30'),
    ('14:30', '15:00'),
    ('15:00', '15:30'),
    ('15:30', '16:00'),
]

print('\n📅 Создание расписания...')
created_slots = 0

for i in range(days_ahead):
    current_date = start_date + timedelta(days=i)
    for doctor in created_doctors:
        for time_start_str, time_end_str in time_slots:
            time_start = time.fromisoformat(time_start_str)
            time_end = time.fromisoformat(time_end_str)
            
            slot, created = ScheduleSlot.objects.get_or_create(
                doctor=doctor,
                date=current_date,
                time_start=time_start,
                defaults={
                    'time_end': time_end,
                    'status': 'free'
                }
            )
            if created:
                created_slots += 1

print('=' * 50)
print(f'✅ Создано {created_slots} слотов расписания на {days_ahead} дней')
print(f'   Всего врачей: {len(created_doctors)}')
print(f'   Слотов на врача в день: {len(time_slots)}')

# Группировка по специализациям
specialization_count = {}
for doctor in created_doctors:
    spec = doctor.specialization
    specialization_count[spec] = specialization_count.get(spec, 0) + 1

print('\n📊 Статистика по специализациям:')
for spec, count in sorted(specialization_count.items()):
    print(f'   • {spec}: {count} врачей')

print('\n' + '=' * 50)
print('📋 ДАННЫЕ ДЛЯ ВХОДА:')
print('=' * 50)
print('\n🌐 Адреса для доступа:')
print('   • Для пациентов: http://127.0.0.1:8000/')
print('   • Для врачей: http://127.0.0.1:8000/doctor/')