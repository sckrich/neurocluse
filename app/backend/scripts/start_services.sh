#!/bin/bash


echo "🚀 Запуск сервисов НЕЙРОШЛЮЗ..."

if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Виртуальное окружение не активировано!"
    echo "Активируйте его командой: source venv/bin/activate"
    echo "Или создайте: python -m venv venv && source venv/bin/activate"
    exit 1
fi

echo "📦 Применение миграций..."
python3 manage.py makemigrations
python3 manage.py migrate

echo "🤖 Заполнение базы данных AI моделями..."
python3 scripts/populate_ai_models.py

echo "📁 Сбор статических файлов..."
python3 manage.py collectstatic --noinput

echo "👤 Создание суперпользователя..."
python3 manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(is_superuser=True).exists():
    User.objects.create_superuser('admin', 'admin@neuroshlyuz.ru', 'admin123')
    print('✅ Суперпользователь создан: admin / admin123')
else:
    print('ℹ️  Суперпользователь уже существует')
"

echo "✅ Все сервисы готовы к запуску!"
echo ""
echo "🌐 Для запуска Django сервера:"
echo "   python3 manage.py runserver"
echo ""
echo "🤖 Для запуска Telegram бота:"
echo "   python3 manage.py run_telegram_bot"
echo ""
echo "📊 Django Admin: http://localhost:8000/admin/"
echo "📖 API Документация: http://localhost:8000/swagger/"
echo "🔍 Health Check: http://localhost:8000/health/"
echo ""
echo "👤 Данные для входа в админку:"
echo "   Email: admin@neuroshlyuz.ru"
echo "   Пароль: admin123"
