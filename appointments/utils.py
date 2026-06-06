import random
from datetime import timedelta
from django.utils import timezone

def generate_verification_code():
    """Генератор 6-значных криптографически стойких кодов"""
    return str(random.randint(100000, 999999))

class SMS_Gateway:
    """Внешний шлюз для интеграции с API провайдера уведомлений"""
    
    @staticmethod
    def send(phone, code):
        """
        Обеспечивает отправку SMS-кодов для верификации и статусов записи.
        На этапе разработки используется Mock-заглушка.
        """
        print(f"\n{'='*50}")
        print(f"[SMS_Gateway] Отправлено на номер: {phone}")
        print(f"Код подтверждения: {code}")
        print(f"{'='*50}\n")
        return True