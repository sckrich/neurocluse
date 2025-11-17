#!/bin/bash

echo "🔧 ИСПРАВЛЕНИЕ И ЗАПУСК НЕЙРОШЛЮЗ..."

# Активируем виртуальное окружение
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "🔄 Активируем виртуальное окружение..."
    source venv/bin/activate
fi

# Обновляем pip и setuptools
echo "📦 Обновляем базовые пакеты..."
python -m pip install --upgrade pip
python -m pip install --upgrade setuptools>=65.0.0
python -m pip install --upgrade wheel

# Исправляем проблему с pkg_resources
echo "🔧 Исправляем pkg_resources..."
python -m pip install --force-reinstall setuptools

# Переустанавливаем проблемные пакеты
echo "📚 Переустанавливаем зависимости..."
python -m pip uninstall -y drf-yasg
python -m pip install drf-yasg==1.21.7

# Устанавливаем все зависимости
echo "📦 Устанавливаем все зависимости..."
python -m pip install -r requirements.txt

# Создаем .env файл если его нет
if [ ! -f ".env" ]; then
    echo "📝 Создаем .env файл..."
    cp .env.example .env
fi

# Создаем миграции
echo "📦 Создаем миграции..."
python manage.py makemigrations users
python manage.py makemigrations ai_models
python manage.py makemigrations chats
python manage.py makemigrations files
python manage.py makemigrations telegram_bot
python manage.py makemigrations core

# Применяем миграции
echo "📦 Применяем миграции..."
python manage.py migrate

# Создаем суперпользователя
echo "👤 Создаем суперпользователя..."
python -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroshlyuz.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(is_superuser=True).exists():
    User.objects.create_superuser('admin', 'admin@neuroshlyuz.ru', 'admin123')
    print('✅ Суперпользователь создан')
else:
    print('ℹ️  Суперпользователь уже существует')
"

# Заполняем AI модели
echo "🤖 Заполняем AI модели..."
python scripts/populate_ai_models.py

# Собираем статические файлы
echo "📁 Собираем статические файлы..."
python manage.py collectstatic --noinput

echo ""
echo "🎉 ВСЕ ИСПРАВЛЕНО И ГОТОВО!"
echo "=========================="
echo ""
echo "🚀 Запускаем сервер..."
python manage.py runserver
