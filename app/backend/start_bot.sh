#!/bin/bash

echo "🤖 Запуск Telegram бота..."

# Активируем виртуальное окружение
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "🔄 Активируем виртуальное окружение..."
    source venv/bin/activate
fi

echo "🚀 Запускаем Telegram бота..."
python manage.py run_telegram_bot
