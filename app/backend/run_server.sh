#!/bin/bash

echo "🌐 Запуск Django сервера..."

# Проверяем виртуальное окружение
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "🔄 Активируем виртуальное окружение..."
    source venv/bin/activate
fi

# Проверяем Django
python -c "import django" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Django не установлен. Запустите сначала:"
    echo "   ./scripts/install_and_run.sh"
    exit 1
fi

# Применяем миграции на всякий случай
echo "📦 Проверяем миграции..."
python manage.py migrate

echo "🚀 Запускаем сервер на http://localhost:8000/"
python manage.py runserver
