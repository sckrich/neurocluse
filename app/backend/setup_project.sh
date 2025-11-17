#!/bin/bash

echo "🚀 ПОЛНАЯ УСТАНОВКА НЕЙРОШЛЮЗ С НУЛЯ"
echo "======================================"

# Проверяем Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python 3.8+ и попробуйте снова."
    exit 1
fi

echo "✅ Python найден: $(python3 --version)"

# 1. Создаем виртуальное окружение
echo ""
echo "📦 Шаг 1: Создание виртуального окружения..."
if [ -d "venv" ]; then
    echo "🗑️  Удаляем старое виртуальное окружение..."
    rm -rf venv
fi

python3 -m venv venv
echo "✅ Виртуальное окружение создано"

# 2. Активируем виртуальное окружение
echo ""
echo "🔄 Шаг 2: Активация виртуального окружения..."
source venv/bin/activate
echo "✅ Виртуальное окружение активировано"

# 3. Обновляем pip
echo ""
echo "⬆️  Шаг 3: Обновление pip..."
python -m pip install --upgrade pip
echo "✅ pip обновлен"

# 4. Устанавливаем зависимости
echo ""
echo "📚 Шаг 4: Установка зависимостей..."
pip install -r requirements.txt
echo "✅ Зависимости установлены"

# 5. Создаем .env файл
echo ""
echo "📝 Шаг 5: Создание .env файла..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ .env файл создан"
else
    echo "ℹ️  .env файл уже существует"
fi

# 6. Создаем миграции
echo ""
echo "📦 Шаг 6: Создание миграций..."
python manage.py makemigrations users
python manage.py makemigrations ai_models
python manage.py makemigrations chats
python manage.py makemigrations files
python manage.py makemigrations telegram_bot
python manage.py makemigrations core
echo "✅ Миграции созданы"

# 7. Применяем миграции
echo ""
echo "📦 Шаг 7: Применение миграций..."
python manage.py migrate
echo "✅ Миграции применены"

# 8. Создаем суперпользователя
echo ""
echo "👤 Шаг 8: Создание суперпользователя..."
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

# 9. Заполняем AI модели
echo ""
echo "🤖 Шаг 9: Заполнение AI моделей..."
python scripts/populate_ai_models.py
echo "✅ AI модели добавлены"

# 10. Собираем статические файлы
echo ""
echo "📁 Шаг 10: Сбор статических файлов..."
python manage.py collectstatic --noinput
echo "✅ Статические файлы собраны"

echo ""
echo "🎉 УСТАНОВКА ЗАВЕРШЕНА УСПЕШНО!"
echo "================================="
echo ""
echo "🌐 Для запуска Django сервера:"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "🤖 Для запуска Telegram бота (в новом терминале):"
echo "   source venv/bin/activate"
echo "   python manage.py run_telegram_bot"
echo ""
echo "📊 Доступные интерфейсы:"
echo "   • Главная (Swagger): http://localhost:8000/"
echo "   • Django Admin: http://localhost:8000/admin/"
echo "   • Health Check: http://localhost:8000/health/"
echo ""
echo "👤 Данные для входа в админку:"
echo "   Email: admin@neuroshlyuz.ru"
echo "   Пароль: admin123"
