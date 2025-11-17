#!/bin/bash

if [ ! -d "venv" ]; then
  echo "Создание виртуального окружения..."
  python3 -m venv venv
fi

echo "Активация виртуального окружения..."
source venv/bin/activate

echo "Обновление pip..."
pip install --upgrade pip

echo "Установка зависимостей из requirements.txt..."
pip install -r requirements.txt

echo "Запуск python3 main.py..."
python3 main.py