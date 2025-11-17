#!/bin/bash

echo "🚀 Полная установка и запуск НЕЙРОШЛЮЗ..."

if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python 3.8+ и попробуйте снова."
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "📝 Создаем .env файл..."
    cp .env.example .env
fi

if [ -d "venv" ]; then
    echo "🗑️  Удаляем старое виртуальное окружение..."
    rm -rf venv
fi

# Создаем виртуальное окружение
echo "📦 Создаем виртуальное окружение..."
python3 -m venv venv

# Активируем виртуальное окружение
echo "🔄 Активируем виртуальное окружение..."
source venv/bin/activate

# Обновляем pip
echo "⬆️  Обновляем pip..."
python -m pip install --upgrade pip

# Устанавливаем зависимости
echo "📚 Устанавливаем зависимости..."
pip install -r requirements.txt

# Проверяем установку Django
echo "🔍 Проверяем установку Django..."
python -c "import django; print(f'Django {django.get_version()} установлен успешно')"

# Создаем миграции
echo "📦 Создаем миграции..."
python manage.py makemigrations

# Применяем миграции
echo "📦 Применяем миграции..."
python manage.py migrate

# Заполняем базу данных AI моделями
echo "🤖 Заполняем базу данных AI моделями..."
python scripts/populate_ai_models.py

# Собираем статические файлы
echo "📁 Собираем статические файлы..."
python manage.py collectstatic --noinput

# Создаем суперпользователя
echo "👤 Создаем суперпользователя..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(is_superuser=True).exists():
    User.objects.create_superuser('admin', 'admin@neuroshlyuz.ru', 'admin123')
    print('✅ Суперпользователь создан: admin / admin123')
else:
    print('ℹ️  Суперпользователь уже существует')
"

echo ""
echo "🎉 Установка завершена успешно!"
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
echo "   • Swagger API: http://localhost:8000/"
echo "   • Django Admin: http://localhost:8000/admin/"
echo "   • Health Check: http://localhost:8000/health/"
echo ""
echo "👤 Данные для входа в админку:"
echo "   Email: admin@neuroshlyuz.ru"
echo "   Пароль: admin123"
