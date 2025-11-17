#!/bin/bash

echo "🌐 Запуск Django сервера..."

# Активируем виртуальное окружение
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "🔄 Активируем виртуальное окружение..."
    source venv/bin/activate
fi

echo "🚀 Запускаем сервер на http://localhost:8000/"
python manage.py runserver
