import os
import logging
import base64
import requests
import json
import time
import re
import random
from io import BytesIO
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)
import pdfplumber
import docx
import textwrap

OPENROUTER_API_KEY = (
    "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"
)
TELEGRAM_TOKEN = "7512228164:AAHRNoLY-UfSSBPMSBCuNRgTNEt1-dpTU5Y"
KANDINSKY_API_KEY = "5398E1F8D152320CD4A2CAD5F7E766C9"
KANDINSKY_SECRET_KEY = "46D87BB049F1CD33BC99F2093EBF1BDC"
KANDINSKY_API_URL = "https://api-key.fusionbrain.ai/"

MODELS = {
    "mistralai/mistral-7b-instruct:free": ("Mistral 7B Instruct", "text", False),
    "deepseek/deepseek-r1-0528:free": ("DeepSeek R1", "text", False),
    "openai/gpt-4.1": ("OpenAI: GPT-4.1", "multimodal", True),
    "google/gemini-2.5-flash-lite-preview-06-17": ("Google: Gemini 2.5 Flash Lite Preview 06-17", "multimodal", True),
    "fusionbrain/kandinsky-3": ("Kandinsky 3.0 (Image Gen)", "image_generation", False),
}

user_models = {}
kandinsky_pipeline_id = None
kandinsky_initialized = False
MAX_DOCUMENT_SIZE = 20 * 1024 * 1024
MAX_TEXT_LENGTH = 100000
MIN_TEXT_LENGTH = 20
MAX_RETRIES = 3

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


class FusionBrainAPI:
    """класс для работы с api kandinsky"""

    def __init__(self):
        self.base_url = KANDINSKY_API_URL
        self.headers = {
            "X-Key": f"Key {KANDINSKY_API_KEY}",
            "X-Secret": f"Secret {KANDINSKY_SECRET_KEY}",
        }

    def get_pipeline_id(self):
        """получаем ID пайплайна для генерации"""
        try:
            response = requests.get(
                f"{self.base_url}key/api/v1/pipelines", headers=self.headers, timeout=10
            )

            if response.status_code == 200:
                pipelines = response.json()
                if pipelines:
                    return pipelines[0]["id"]
                else:
                    logger.error("Не найдены доступные пайплайны")
            else:
                logger.error(
                    f"Ошибка получения пайплайнов: {response.status_code} - {response.text}"
                )
        except Exception as e:
            logger.exception(f"Ошибка при получении пайплайна: {str(e)}")
        return None

    def generate_image(
        self, prompt: str, width: int = 1024, height: int = 1024, num_images: int = 1
    ):
        """генерация изображения по текстовому описанию"""
        pipeline_id = self.get_pipeline_id()
        if not pipeline_id:
            return None, "Не удалось получить pipeline ID"

        params = {
            "type": "GENERATE",
            "numImages": num_images,
            "width": width,
            "height": height,
            "generateParams": {"query": prompt},
        }

        files = {
            "pipeline_id": (None, str(pipeline_id)),
            "params": (None, json.dumps(params), "application/json"),
        }

        try:
            response = requests.post(
                f"{self.base_url}key/api/v1/pipeline/run",
                headers=self.headers,
                files=files,
                timeout=30,
            )

            if response.status_code in [200, 201]:
                data = response.json()
                return data.get("uuid"), None
            else:
                logger.error(
                    f"Ошибка запуска генерации: {response.status_code} - {response.text}"
                )
                return None, f"API error: {response.text}"

        except Exception as e:
            logger.exception(f"Ошибка при запуске генерации: {str(e)}")
            return None, str(e)

    def check_generation_status(self, uuid: str, attempts: int = 20, delay: int = 2):
        """проверка статуса генерации"""
        try:
            for _ in range(attempts):
                response = requests.get(
                    f"{self.base_url}key/api/v1/pipeline/status/{uuid}",
                    headers=self.headers,
                    timeout=10,
                )

                if response.status_code == 200:
                    data = response.json()
                    status = data.get("status")

                    if status == "DONE":
                        return data.get("result", {}).get("files", []), None
                    elif status == "FAIL":
                        return None, data.get("error", "Неизвестная ошибка генерации")

                time.sleep(delay)

            return None, "Время ожидания истекло"

        except Exception as e:
            logger.exception(f"Ошибка при проверке статуса: {str(e)}")
            return None, str(e)


def initialize_kandinsky():
    """инициализация модели Kandinsky при запуске бота"""
    global kandinsky_pipeline_id, kandinsky_initialized

    try:
        logger.info("Инициализация Kandinsky 3.0")
        fb_api = FusionBrainAPI()
        pipeline_id = fb_api.get_pipeline_id()

        if pipeline_id:
            kandinsky_pipeline_id = pipeline_id
            kandinsky_initialized = True
            logger.info(f"Kandinsky инициализирован, pipeline_id: {pipeline_id}")
        else:
            logger.error("Не удалось получить pipeline_id для Kandinsky")

    except Exception as e:
        logger.exception(f"Ошибка инициализации Kandinsky: {str(e)}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """обработка команды /start"""
    user = update.effective_user
    welcome_text = (
        f"Привет, {user.first_name}! Я Нейрошлюз для АНО\n\n"
        "Я могу:\n"
        " Отвечать на текстовые запросы\n"
        " Анализировать изображения\n"
        " Генерировать изображения по описанию\n"
        " Обрабатывать документы (PDF, DOCX, изображения)\n\n"
        "Сначала выбери модель командой /models\n"
        "Затем отправь мне текст, изображение или файл!"
    )

    if not kandinsky_initialized:
        welcome_text += "\n\n Генерация изображений временно недоступна"

    await update.message.reply_text(welcome_text)


async def list_models(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """показать список доступных моделей с кнопками"""
    keyboard = []
    for model_id, (model_name, model_type, _) in MODELS.items():
        if model_type == "multimodal":
            icon = " 🖼️"
        elif model_type == "image_generation":
            icon = " 🎨"
            if not kandinsky_initialized:
                icon = " ⚠️ (недоступно)"
        else:
            icon = ""

        keyboard.append(
            [InlineKeyboardButton(f"{model_name}{icon}", callback_data=model_id)]
        )

    reply_markup = InlineKeyboardMarkup(keyboard)
    help_text = "Выбери нейросеть для обработки запросов:\n🖼️ - Анализ изображений\n🎨 - Генерация изображений\n\nВсе модели бесплатные"

    if not kandinsky_initialized:
        help_text += "\n\n Kandinsky временно недоступен для генерации изображений"

    await update.message.reply_text(help_text, reply_markup=reply_markup)


async def handle_model_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """обработка выбора модели"""
    query = update.callback_query
    await query.answer()

    model_id = query.data
    user_id = query.from_user.id
    user_models[user_id] = model_id

    model_name, model_type, _ = MODELS.get(
        model_id, ("Unknown Model", "unknown", False)
    )

    if model_type == "multimodal":
        icon = " 🖼️"
    elif model_type == "image_generation":
        icon = " 🎨"
    else:
        icon = ""

    response_text = f" Выбрана модель: {model_name}{icon}\n"

    if model_type == "image_generation":
        if kandinsky_initialized:
            response_text += "Теперь отправь текстовое описание для генерации изображения!"
        else:
            response_text += " Генерация изображений временно недоступна. Выберите другую модель."
            if user_id in user_models:
                del user_models[user_id]
    else:
        response_text += "Теперь отправь мне текст, изображение или файл!"

    await query.edit_message_text(response_text)


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """обработка текстовых сообщений"""
    user_id = update.message.from_user.id
    user_message = update.message.text

    if user_id not in user_models:
        # По умолчанию используем Claude
        user_models[user_id] = "mistralai/mistral-7b-instruct:free"
    
    model_id = user_models[user_id]
    model_name, model_type, _ = MODELS.get(
        model_id, ("Unknown Model", "unknown", False)
    )

    if model_type == "image_generation":
        if kandinsky_initialized:
            await generate_kandinsky_image(update, user_message)
        else:
            await update.message.reply_text(
                " Генерация изображений временно недоступна. Пожалуйста, выберите другую модель командой /models"
            )
    else:
        await send_openrouter_request(update, model_id, user_message)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """обработка фотографий"""
    user_id = update.message.from_user.id
    caption = update.message.caption or "Что изображено на картинке?"

    if user_id not in user_models:
        user_models[user_id] = "mistralai/mistral-7b-instruct:free"
    
    model_id = user_models[user_id]
    model_name, model_type, supports_images = MODELS.get(
        model_id, ("Unknown Model", "unknown", False)
    )

    if model_type != "multimodal" or not supports_images:
        await update.message.reply_text(
            f" Выбранная модель {model_name} не поддерживает анализ изображений.\n"
            "Пожалуйста, выберите мультимодальную модель командой /models"
        )
        return

    photo_index = -2 if len(update.message.photo) > 1 else -1
    photo_file = await update.message.photo[photo_index].get_file()
    photo_bytes = await photo_file.download_as_bytearray()

    base64_image = base64.b64encode(photo_bytes).decode("utf-8")

    await send_openrouter_request(update, model_id, caption, base64_image)


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """обработка документов и файлов"""
    user_id = update.message.from_user.id
    caption = update.message.caption or "Проанализируй этот документ"

    if user_id not in user_models:
        user_models[user_id] = "mistralai/mistral-7b-instruct:free"
    
    model_id = user_models[user_id]
    model_name, model_type, _ = MODELS.get(
        model_id, ("Unknown Model", "unknown", False)
    )

    document = update.message.document
    file_name = document.file_name.lower() if document.file_name else "document"
    file_size = document.file_size

    if file_size > MAX_DOCUMENT_SIZE:
        await update.message.reply_text(
            f" Размер файла слишком большой ({file_size / 1024 / 1024:.1f} MB). "
            f"Максимальный размер: {MAX_DOCUMENT_SIZE / 1024 / 1024} MB"
        )
        return

    processing_msg = await update.message.reply_text(f"📄 Обрабатываю файл: {file_name}...")

    try:
        file = await context.bot.get_file(document.file_id)
        file_bytes = await file.download_as_bytearray()
        
        if file_name.endswith(('.jpg', '.jpeg', '.png')):
            base64_image = base64.b64encode(file_bytes).decode("utf-8")
            await processing_msg.edit_text(f"🖼️ Анализирую изображение: {file_name}...")
            await send_openrouter_request(update, model_id, caption, base64_image)
            
        elif file_name.endswith(('.pdf', '.docx', '.txt')):
            await processing_msg.edit_text(f"📄 Извлекаю текст из {file_name}...")
            text = extract_text_from_file(file_bytes, file_name)
            
            if len(text.strip()) < MIN_TEXT_LENGTH:
                raise Exception(f"Извлечено слишком мало текста ({len(text.strip())} символов). Возможно, документ сканированный.")
                
            if len(text) > MAX_TEXT_LENGTH:
                text = text[:MAX_TEXT_LENGTH]
                text += "\n\n[Текст обрезан до максимальной длины]"
                
            prompt = f"{caption}\n\nСодержимое файла:\n{text}"
            await processing_msg.edit_text(f"🧠 Анализирую текст из {file_name}...")
            await send_openrouter_request(update, model_id, prompt)
            
        else:
            await update.message.reply_text(" Неподдерживаемый формат файла")
            
    except Exception as e:
        error_msg = f" Ошибка обработки файла: {str(e)}"
        if "мало текста" in str(e).lower():
            error_msg += "\n\nРекомендация: Если это сканированный документ, отправьте его как изображение (JPG/PNG)"
            
        if len(error_msg) > 4000:
            for i in range(0, len(error_msg), 4000):
                await update.message.reply_text(error_msg[i:i+4000])
        else:
            await update.message.reply_text(error_msg)
        logger.exception(f"Ошибка обработки файла: {str(e)}")


def extract_text_from_file(file_bytes: bytes, file_name: str) -> str:
    """Извлекает текст из файла в зависимости от его типа"""
    try:
        if file_name.endswith('.pdf'):
            return extract_text_from_pdf(file_bytes)
        elif file_name.endswith('.docx'):
            return extract_text_from_docx(file_bytes)
        elif file_name.endswith('.txt'):
            return extract_text_from_txt(file_bytes)
        else:
            return ""
    except Exception as e:
        logger.error(f"Ошибка извлечения текста: {str(e)}")
        raise


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """извлечение текста из PDF с использованием pdfplumber"""
    text = ""
    try:
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
        
        # Удаляем лишние пробелы и переносы
        text = re.sub(r'\s+', ' ', text).strip()
        
        if not text or len(text.strip()) < MIN_TEXT_LENGTH:
            raise Exception("Не удалось извлечь текст из PDF. Возможно, документ сканированный.")
            
        return text
    except Exception as e:
        logger.error(f"Ошибка извлечения текста из PDF: {str(e)}")
        raise Exception("Не удалось прочитать PDF файл")


def extract_text_from_docx(file_bytes: bytes) -> str:
    """извлечение текста из DOCX"""
    text = ""
    try:
        with BytesIO(file_bytes) as docx_file:
            doc = docx.Document(docx_file)
            for para in doc.paragraphs:
                text += para.text + "\n"
                
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + "\n"
    except Exception as e:
        logger.error(f"Ошибка извлечения текста из DOCX: {str(e)}")
        raise Exception("Не удалось прочитать DOCX файл")
    return text.strip()


def extract_text_from_txt(file_bytes: bytes) -> str:
    """извлечение текста из TXT"""
    try:
        encodings = ['utf-8', 'cp1251', 'iso-8859-5', 'koi8-r']
        for encoding in encodings:
            try:
                text = file_bytes.decode(encoding, errors='strict')
                return text.strip()
            except UnicodeDecodeError:
                continue
        
        text = file_bytes.decode('utf-8', errors='replace')
        return text.strip()
    except Exception as e:
        logger.error(f"Ошибка декодирования TXT файла: {str(e)}")
        raise Exception("Не удалось декодировать текстовый файл")


def get_alternative_model(current_model, is_multimodal=False):
    """Возвращает альтернативную модель того же типа"""
    try:
        same_type_models = [
            model_id for model_id, (_, model_type, supports_images) in MODELS.items()
            if (model_type == "multimodal" if is_multimodal else model_type == "text")
            and model_id != current_model
            and "kandinsky" not in model_id
        ]
        
        if same_type_models:
            return random.choice(same_type_models)
        
        text_models = [
            model_id for model_id, (_, model_type, _) in MODELS.items()
            if model_type == "text" and "kandinsky" not in model_id
        ]
        return random.choice(text_models) if text_models else "anthropic/claude-3-haiku:free"
    
    except Exception as e:
        logger.error(f"Ошибка выбора альтернативной модели: {str(e)}")
        return "anthropic/claude-3-haiku:free"


async def send_openrouter_request(
    update: Update, model_id: str, prompt: str, image_base64: str = None
):
    """отправка запроса в openrouter API с улучшенной обработкой ответа"""
    user_id = update.message.from_user.id
    is_multimodal = image_base64 is not None
    retry_count = 0
    
    while retry_count < MAX_RETRIES:
        try:
            messages = [{"role": "user", "content": []}]

            messages[0]["content"].append({"type": "text", "text": prompt})

            if image_base64:
                messages[0]["content"].append(
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}",
                            "detail": "high"
                        }
                    }
                )

            request_data = {
                "model": model_id,
                "messages": messages,
                "max_tokens": 8000
            }

            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=request_data,
                timeout=180,
            )

            if response.status_code == 200:
                result = response.json()
                
                # Проверяем, есть ли ответ от модели
                if "choices" not in result or len(result["choices"]) == 0:
                    await update.message.reply_text("❌ Модель не вернула ответ")
                    logger.error(f"Пустой ответ от модели: {response.text}")
                    return
                    
                ai_response = result["choices"][0]["message"]["content"]
                
                if not ai_response.strip():
                    await update.message.reply_text("❌ Модель вернула пустой ответ")
                    logger.error(f"Пустой ответ от модели: {response.text}")
                    return
                    
                ai_response = ai_response.replace('\x00', '').strip()
                
                parts = []
                current_part = ""
                
                paragraphs = ai_response.split('\n\n')
                
                for paragraph in paragraphs:
                    if len(current_part) + len(paragraph) > 3800:
                        if current_part:
                            parts.append(current_part)
                            current_part = ""
                        
                        if len(paragraph) > 3800:
                            sentences = re.split(r'(?<=[.!?])\s+', paragraph)
                            for sentence in sentences:
                                if len(current_part) + len(sentence) > 3800:
                                    if current_part:
                                        parts.append(current_part)
                                    current_part = sentence
                                else:
                                    current_part += " " + sentence
                        else:
                            current_part = paragraph
                    else:
                        current_part += "\n\n" + paragraph if current_part else paragraph
                
                if current_part:
                    parts.append(current_part)
                
                for i, part in enumerate(parts):
                    prefix = f"📄 Часть {i+1}/{len(parts)}:\n\n" if len(parts) > 1 else ""
                    await update.message.reply_text(prefix + part)
                    
                logger.info(f"Успешный запрос к {model_id}")
                return
            
            elif response.status_code == 429:
                retry_count += 1
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "Rate limit exceeded")
                logger.warning(f"Rate limit for model {model_id} (attempt {retry_count}/{MAX_RETRIES}): {error_msg}")
                
                new_model_id = get_alternative_model(model_id, is_multimodal)
                logger.info(f"Переключаюсь на альтернативную модель: {new_model_id}")
                
                user_models[user_id] = new_model_id
                model_id = new_model_id
                
                model_name = next((name for mid, (name, _, _) in MODELS.items() if mid == new_model_id), "Claude 3 Haiku")
                await update.message.reply_text(
                    f"⚠️ Превышен лимит запросов. Переключаюсь на модель: {model_name}..."
                )
                continue
            
            else:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "Unknown error")
                full_error = f"Ошибка API ({response.status_code}): {error_msg}"
                
                logger.error(f"API Error {response.status_code}: {response.text}")
                
                if len(full_error) > 4000:
                    for i in range(0, len(full_error), 4000):
                        await update.message.reply_text(full_error[i:i+4000])
                else:
                    await update.message.reply_text(full_error)
                return

        except Exception as e:
            await update.message.reply_text(f"Произошла ошибка: {str(e)}")
            logger.exception("Ошибка при обработке запроса")
            return
    
    await update.message.reply_text(
        "Не удалось обработать запрос после нескольких попыток. "
        "Пожалуйста, попробуйте позже или выберите другую модель командой /models"
    )


async def generate_kandinsky_image(update: Update, prompt: str):
    """генерация изображения с помощью kandinsky (ограничено 1024x1024)"""
    try:
        if not kandinsky_initialized:
            await update.message.reply_text(
                " Модель Kandinsky не инициализирована. Повторите попытку позже."
            )
            logger.error("Попытка генерации без инициализированной модели Kandinsky")
            return

        await update.message.reply_text(
            " Генерация изображения началась... Обычно это занимает 15-30 секунд."
        )

        fb_api = FusionBrainAPI()

        uuid, error = fb_api.generate_image(prompt, width=1024, height=1024)
        if not uuid:
            await update.message.reply_text(f" Ошибка запуска генерации: {error}")
            return

        await update.message.reply_text(" Обрабатываю ваш запрос...")
        images, error = fb_api.check_generation_status(uuid, attempts=30, delay=3)

        if images:
            image_data = images[0]

            try:
                image_bytes = base64.b64decode(image_data)
            except Exception as e:
                await update.message.reply_text(" Ошибка декодирования изображения")
                logger.error(f"Ошибка декодирования: {str(e)}")
                return

            await update.message.reply_photo(
                photo=image_bytes, caption=f"Сгенерировано по запросу: {prompt}"
            )
            logger.info(
                f"Успешная генерация изображения Kandinsky для промпта: {prompt}"
            )
        elif error:
            await update.message.reply_text(f" Ошибка генерации: {error}")
            logger.error(f"Ошибка генерации Kandinsky: {error}")
        else:
            await update.message.reply_text(
                " Время генерации истекло. Попробуйте еще раз с другим описанием."
            )
            logger.warning("Таймаут генерации изображения Kandinsky")

    except Exception as e:
        await update.message.reply_text(f" Критическая ошибка при генерации: {str(e)}")
        logger.exception("Ошибка при генерации изображения Kandinsky")


def main():
    """Запуск бота"""
    initialize_kandinsky()

    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Регистрация обработчиков
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("models", list_models))
    application.add_handler(CallbackQueryHandler(handle_model_selection))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)
    )
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))

    application.run_polling()
    logger.info("Бот запущен")


if __name__ == "__main__":
    main()