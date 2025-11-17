# НЕЙРОШЛЮЗ - Полноценный Backend

## 🚀 Быстрый старт

### 1. Клонирование и установка

\`\`\`bash
git clone <repository-url>
cd neuroshlyuz-backend

python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

cp .env.example .env
\`\`\`

### 2. Запуск одной командой

\`\`\`bash
chmod +x scripts/start_services.sh

./scripts/start_services.sh
\`\`\`

### 3. Запуск сервисов

**Терминал - Django сервер:**
\`\`\`bash
python manage.py runserver
\`\`\`

## 📊 Доступные интерфейсы

После запуска доступны:

- **🏠 Главная (Swagger)**: http://localhost:8000/
- **📖 API Документация**: http://localhost:8000/swagger/
- **👤 Django Admin**: http://localhost:8000/admin/
- **🔍 Health Check**: http://localhost:8000/health/

### Данные для входа в админку:
- **Email**: admin@neuroshlyuz.ru
- **Пароль**: admin123

## 📁 Поддерживаемые форматы файлов

### Документы:
- **PDF** - извлечение текста
- **DOCX** - извлечение текста и таблиц
- **XLSX/XLS** - извлечение данных из всех листов
- **TXT** - поддержка разных кодировок

### Изображения:
- **JPG/JPEG** - анализ содержимого
- **PNG** - анализ содержимого
- **GIF, BMP** - базовый анализ

## 🧠 AI Модели

Доступные модели:
- **Mistral 7B Instruct** - быстрая текстовая модель
- **DeepSeek R1** - продвинутая текстовая модель
- **OpenAI GPT-4.1** - мультимодальная модель
- **Google Gemini 2.5 Flash** - быстрая мультимодальная
- **Kandinsky 3.0** - генерация изображений

## 📊 API Endpoints

### Аутентификация
- `POST /api/v1/auth/register/` - Регистрация
- `POST /api/v1/auth/login/` - Вход
- `GET /api/v1/auth/profile/` - Профиль

### AI Модели
- `GET /api/v1/ai-models/` - Список моделей
- `GET /api/v1/ai-models/usage/` - Статистика

### Чаты
- `GET /api/v1/chats/` - Список чатов
- `POST /api/v1/chats/` - Создать чат
- `POST /api/v1/chats/{id}/send/` - Отправить сообщение

### Файлы
- `POST /api/v1/files/upload/` - Загрузить файл
- `GET /api/v1/files/` - Список файлов
- `GET /api/v1/files/{id}/text/` - Извлеченный текст

## 📝 Логирование

Логи сохраняются в директории `logs/`:
- `neuroshlyuz.log` - основные логи Django
- `telegram_bot.log` - логи Telegram бота

## 🛠 Разработка

### Структура проекта:
\`\`\`
backend/
├── apps/
│   ├── users/          # Пользователи
│   ├── ai_models/      # AI модели
│   ├── chats/          # Чаты и сообщения
│   ├── files/          # Файлы
│   ├── telegram_bot/   # Telegram бот
│   └── core/           # Общие компоненты
├── scripts/            # Утилиты
├── logs/               # Логи
└── media/              # Загруженные файлы
\`\`\`
