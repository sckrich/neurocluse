#!/usr/bin/env python3
"""
Скрипт для исправления базы данных
"""
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroshlyuz.settings')
django.setup()

from django.core.management import execute_from_command_line

def fix_database():
    """Исправление базы данных"""
    
    print("🔧 Исправляем базу данных...")
    
    db_path = 'db.sqlite3'
    if os.path.exists(db_path):
        print("🗑️  Удаляем старую базу данных...")
        os.remove(db_path)
    
    print("🗑️  Очищаем миграции...")
    apps_dirs = ['apps/users', 'apps/ai_models', 'apps/chats', 'apps/files', 'apps/telegram_bot', 'apps/core']
    
    for app_dir in apps_dirs:
        migrations_dir = os.path.join(app_dir, 'migrations')
        if os.path.exists(migrations_dir):
            for file in os.listdir(migrations_dir):
                if file.endswith('.py') and file != '__init__.py':
                    file_path = os.path.join(migrations_dir, file)
                    os.remove(file_path)
                    print(f"   Удален: {file_path}")
    
    print("📦 Создаем новые миграции...")
    execute_from_command_line(['manage.py', 'makemigrations'])
    
    print("📦 Применяем миграции...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    print("👤 Создаем суперпользователя...")
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    if not User.objects.filter(is_superuser=True).exists():
        User.objects.create_superuser('admin', 'admin@neuroshlyuz.ru', 'admin123')
        print('✅ Суперпользователь создан: admin / admin123')
    else:
        print('ℹ️  Суперпользователь уже существует')
    
    print("✅ База данных исправлена!")

if __name__ == '__main__':
    fix_database()
