#!/usr/bin/env python3
"""
Экстренное исправление проблем с pkg_resources
"""
import subprocess
import sys
import os

def emergency_fix():
    """Экстренное исправление"""
    
    print("🚨 ЭКСТРЕННОЕ ИСПРАВЛЕНИЕ...")
    
    commands = [
        "python -m pip install --upgrade pip",
        "python -m pip install --upgrade setuptools>=65.0.0",
        "python -m pip install --upgrade wheel",
        "python -m pip install --force-reinstall setuptools",
        "python -m pip install Django==4.2.7",
        "python -m pip install djangorestframework==3.14.0",
        "python -m pip install python-decouple==3.8",
        "python -m pip install drf-yasg==1.21.7",
    ]
    
    for cmd in commands:
        print(f"🔄 {cmd}")
        try:
            subprocess.run(cmd, shell=True, check=True)
            print("✅ Успешно")
        except subprocess.CalledProcessError as e:
            print(f"❌ Ошибка: {e}")
    
    print("\n🎉 Исправление завершено!")
    print("🚀 Попробуйте: python manage.py runserver")

if __name__ == "__main__":
    emergency_fix()
