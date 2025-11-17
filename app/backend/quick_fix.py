<<<<<<< HEAD
#!/usr/bin/env python3
"""
Быстрое исправление проблем с зависимостями
"""
import subprocess
import sys
import os

def install_package(package):
    """Установка пакета через pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} установлен успешно")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Ошибка установки {package}")
        return False

def main():
    print("🔧 Быстрое исправление зависимостей...")
    
    critical_packages = [
        "setuptools>=65.0.0",
        "pkg_resources",
        "Django==4.2.7",
        "djangorestframework==3.14.0"
    ]
    
    for package in critical_packages:
        print(f"📦 Устанавливаем {package}...")
        install_package(package)
    
    print("\n✅ Исправление завершено!")
    print("🚀 Попробуйте запустить: python manage.py runserver")

if __name__ == "__main__":
    main()
=======
#!/usr/bin/env python3
"""
Быстрое исправление проблем с зависимостями
"""
import subprocess
import sys
import os

def install_package(package):
    """Установка пакета через pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} установлен успешно")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Ошибка установки {package}")
        return False

def main():
    print("🔧 Быстрое исправление зависимостей...")
    
    # Список критически важных пакетов
    critical_packages = [
        "setuptools>=65.0.0",
        "pkg_resources",
        "Django==4.2.7",
        "djangorestframework==3.14.0"
    ]
    
    for package in critical_packages:
        print(f"📦 Устанавливаем {package}...")
        install_package(package)
    
    print("\n✅ Исправление завершено!")
    print("🚀 Попробуйте запустить: python manage.py runserver")

if __name__ == "__main__":
    main()
>>>>>>> 2417a39d (fix: start easy backend)
