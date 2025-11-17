#!/bin/bash

echo "🔧 Настройка окружения для НЕЙРОШЛЮЗ..."

# Проверяем Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python 3.8+ и попробуйте снова."
    exit 1
fi

echo "✅ Python найден: $(python3 --version)"

# Удаляем старое виртуальное окружение если есть
if [ -d "venv" ]; then
    echo "🗑️  Удаляем старое виртуальное окружение..."
    rm -rf venv
fi

# Создаем новое виртуальное окружение
echo "📦 Создаем виртуальное окружение..."
python3 -m venv venv

# Активируем виртуальное окружение
echo "🔄 Активируем виртуальное окружение..."
source venv/bin/activate

# Обновляем pip
echo "⬆️  Обновляем pip..."
pip install --upgrade pip

# Устанавливаем зависимости
echo "📚 Устанавливаем зависимости..."
pip install -r requirements.txt

echo "✅ Окружение настроено!"
echo ""
echo "🚀 Теперь выполните:"
echo "   source venv/bin/activate"
echo "   python manage.py migrate"
echo "   python manage.py runserver"
