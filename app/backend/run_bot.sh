#!/bin/bash

echo "🤖 Запуск Telegram бота..."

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

echo "🚀 Запускаем Telegram бота..."
python manage.py run_telegram_bot
