#!/usr/bin/env python3
"""
Скрипт для исправления проблем с установкой
"""
import subprocess
import sys
import os

def run_command(command):
    """Выполнение команды с выводом"""
    print(f"🔄 Выполняем: {command}")
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Ошибка: {result.stderr}")
        return False
    else:
        if result.stdout:
            print(f"✅ {result.stdout}")
        return True

def fix_installation():
    """Исправление установки"""
    
    print("🔧 ИСПРАВЛЕНИЕ ПРОБЛЕМ С УСТАНОВКОЙ...")
    
    # 1. Обновляем pip, setuptools и wheel
    print("\n1. Обновление базовых пакетов...")
    run_command("python -m pip install --upgrade pip")
    run_command("python -m pip install --upgrade setuptools>=65.0.0")
    run_command("python -m pip install --upgrade wheel")
    
    # 2. Устанавливаем pkg_resources отдельно
    print("\n2. Установка pkg_resources...")
    run_command("python -m pip install --upgrade setuptools")
    
    # 3. Переустанавливаем проблемные пакеты
    print("\n3. Переустановка проблемных пакетов...")
    run_command("python -m pip uninstall -y drf-yasg")
    run_command("python -m pip install drf-yasg==1.21.7")
    
    # 4. Устанавливаем все зависимости заново
    print("\n4. Установка всех зависимостей...")
    run_command("python -m pip install -r requirements.txt")
    
    print("\n✅ Исправление завершено!")
    print("🚀 Теперь попробуйте: python manage.py runserver")

if __name__ == "__main__":
    fix_installation()
