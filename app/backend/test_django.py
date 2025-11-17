#!/usr/bin/env python3
"""
Тест Django после исправления
"""
import os
import sys

def test_django():
    """Тестирование Django"""
    
    print("🧪 Тестирование Django...")
    
    try:
        import django
        print(f"✅ Django {django.get_version()} импортирован успешно")
        
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroshlyuz.settings')
        django.setup()
        print("✅ Django настроен успешно")
        
        from django.contrib.auth import get_user_model
        print("✅ Модели импортированы успешно")
        
        print("\n🎉 Все работает! Можно запускать сервер:")
        print("python manage.py runserver")
        
    except Exception as e:
        print(f"❌ Ошибка: {str(e)}")
        print("\n🔧 Попробуйте:")
        print("python emergency_fix.py")

if __name__ == "__main__":
    test_django()
