#!/bin/bash

echo "🔧 Исправляем зависимости..."

<<<<<<< HEAD
=======
# Активируем виртуальное окружение если не активировано
>>>>>>> 2417a39d (fix: start easy backend)
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "🔄 Активируем виртуальное окружение..."
    source venv/bin/activate
fi

<<<<<<< HEAD
echo "📦 Устанавливаем недостающие пакеты..."
pip install setuptools pkg_resources

=======
# Устанавливаем только недостающие пакеты
echo "📦 Устанавливаем недостающие пакеты..."
pip install setuptools pkg_resources

# Если pkg_resources все еще не работает, устанавливаем через setuptools
>>>>>>> 2417a39d (fix: start easy backend)
echo "🔧 Дополнительная установка setuptools..."
pip install --upgrade setuptools

echo "✅ Исправление завершено!"
echo "🚀 Теперь попробуйте: python manage.py runserver"
