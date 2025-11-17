#!/usr/bin/env python3
"""
Полное исправление всех проблем с базой данных
"""
import os
import sys
import shutil
import subprocess

def run_command(command):
    """Выполнение команды с выводом"""
    print(f"🔄 Выполняем: {command}")
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Ошибка: {result.stderr}")
        return False
    else:
        print(f"✅ Успешно: {result.stdout}")
        return True

def complete_fix():
    """Полное исправление"""
    
    print("🔧 ПОЛНОЕ ИСПРАВЛЕНИЕ БАЗЫ ДАННЫХ...")
    
    # 1. Удаляем все файлы базы данных
    print("\n1. Очистка старых файлов...")
    files_to_remove = ['db.sqlite3', 'db.sqlite3-journal']
    for file in files_to_remove:
        if os.path.exists(file):
            os.remove(file)
            print(f"   Удален: {file}")
    
    # 2. Удаляем все миграции
    print("\n2. Очистка миграций...")
    apps = ['users', 'ai_models', 'chats', 'files', 'telegram_bot', 'core']
    for app in apps:
        migrations_dir = f'apps/{app}/migrations'
        if os.path.exists(migrations_dir):
            for file in os.listdir(migrations_dir):
                if file.endswith('.py') and file != '__init__.py':
                    file_path = os.path.join(migrations_dir, file)
                    os.remove(file_path)
                    print(f"   Удален: {file_path}")
    
    # 3. Создаем миграции для каждого приложения
    print("\n3. Создание новых миграций...")
    for app in apps:
        if not run_command(f"python manage.py makemigrations {app}"):
            print(f"❌ Ошибка создания миграций для {app}")
            return False
    
    # 4. Применяем миграции
    print("\n4. Применение миграций...")
    if not run_command("python manage.py migrate"):
        print("❌ Ошибка применения миграций")
        return False
    
    # 5. Создаем суперпользователя
    print("\n5. Создание суперпользователя...")
    create_superuser_script = '''
import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "neuroshlyuz.settings")
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

if not User.objects.filter(is_superuser=True).exists():
    User.objects.create_superuser("admin", "admin@neuroshlyuz.ru", "admin123")
    print("✅ Суперпользователь создан: admin / admin123")
else:
    print("ℹ️  Суперпользователь уже существует")
'''
    
    with open('temp_create_user.py', 'w') as f:
        f.write(create_superuser_script)
    
    if run_command("python temp_create_user.py"):
        os.remove('temp_create_user.py')
    
    # 6. Заполняем AI модели
    print("\n6. Заполнение AI моделей...")
    run_command("python scripts/populate_ai_models.py")
    
    print("\n🎉 ИСПРАВЛЕНИЕ ЗАВЕРШЕНО!")
    print("\n🚀 Теперь запустите: python manage.py runserver")

if __name__ == '__main__':
    complete_fix()
