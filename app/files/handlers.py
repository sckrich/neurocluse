from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
import base64
import re
import requests
import logging
from io import BytesIO
from config import MODELS, DEFAULT_MODEL, MAX_DOCUMENT_SIZE, MIN_TEXT_LENGTH, OPENROUTER_API_KEY, MAX_TEXT_LENGTH
from utils import extract_text_from_file
from openrouter import send_openrouter_request
from kandinsky import generate_kandinsky_image, initialize_kandinsky
from converter import convert_to_html, convert_to_markdown
from user_data import user_models, user_last_responses
from telegram.ext import (
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)

logger = logging.getLogger(__name__)

kandinsky_initialized = initialize_kandinsky()

async def get_image_description(update: Update, model_id: str, image_base64: str) -> str:
    """Получить текстовое описание изображения"""
    messages = [{"role": "user", "content": [
        {"type": "text", "text": "Подробно опиши, что изображено на картинке"},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
    ]}]
    
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
        json={"model": model_id, "messages": messages}
    )
    
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    return "Не удалось получить описание изображения"

def setup_handlers(application):
    """Регистрация обработчиков"""
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("models", list_models))
    application.add_handler(CommandHandler("html", get_html))
    application.add_handler(CommandHandler("markdown", get_markdown))
    application.add_handler(CallbackQueryHandler(handle_model_selection))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка команды /start"""
    user = update.effective_user
    welcome_text = (
        f"Привет, {user.first_name}! Я Нейрошлюз для АНО\n\n"
        "Я могу:\n"
        "• Отвечать на текстовые запросы\n"
        "• Анализировать изображения\n"
        "• Генерировать изображения по описанию\n"
        "• Обрабатывать документы (PDF, DOCX, изображения)\n"
        "• Предоставлять ответы в HTML/Markdown\n\n"
        "Сначала выбери модель командой /models\n"
        "Затем отправь мне текст, изображение или файл!"
    )

    if not kandinsky_initialized:
        welcome_text += "\n\n⚠️ Генерация изображений временно недоступна"

    await update.message.reply_text(welcome_text)

async def list_models(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать список доступных моделей с кнопками"""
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
        help_text += "\n\n⚠️ Kandinsky временно недоступен"

    await update.message.reply_text(help_text, reply_markup=reply_markup)

async def handle_model_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора модели"""
    query = update.callback_query
    await query.answer()

    model_id = query.data
    user_id = query.from_user.id
    user_models[user_id] = model_id

    model_name, model_type, _ = MODELS.get(model_id, ("Unknown Model", "unknown", False))

    if model_type == "multimodal":
        icon = " 🖼️"
    elif model_type == "image_generation":
        icon = " 🎨"
    else:
        icon = ""

    response_text = f"✅ Выбрана модель: {model_name}{icon}\n"

    if model_type == "image_generation":
        if kandinsky_initialized:
            response_text += "Теперь отправь текстовое описание для генерации изображения!"
        else:
            response_text += "⚠️ Генерация изображений недоступна. Выберите другую модель."
            del user_models[user_id]
    else:
        response_text += "Теперь отправь мне текст, изображение или файл!"

    await query.edit_message_text(response_text)

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    user_id = update.message.from_user.id
    user_message = update.message.text

    if user_id not in user_models:
        user_models[user_id] = DEFAULT_MODEL
    
    model_id = user_models[user_id]
    model_name, model_type, _ = MODELS.get(model_id, ("Unknown Model", "unknown", False))

    if model_type == "image_generation":
        if kandinsky_initialized:
            await generate_kandinsky_image(update, user_message)
        else:
            await update.message.reply_text(
                "⚠️ Генерация изображений недоступна. Выберите другую модель /models"
            )
    else:
        await send_openrouter_request(update, context, model_id, user_message)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка фотографий"""
    user_id = update.message.from_user.id
    caption = update.message.caption or "Что изображено на картинке?"

    if user_id not in user_models:
        user_models[user_id] = DEFAULT_MODEL
    
    model_id = user_models[user_id]
    model_name, model_type, supports_images = MODELS.get(
        model_id, ("Unknown Model", "unknown", False))

    if supports_images:
        photo_index = -2 if len(update.message.photo) > 1 else -1
        photo_file = await update.message.photo[photo_index].get_file()
        photo_bytes = await photo_file.download_as_bytearray()
        base64_image = base64.b64encode(photo_bytes).decode("utf-8")
        await send_openrouter_request(update, context, model_id, caption, base64_image)
    else:
        await update.message.reply_text(
            f"⚠️ Выбранная модель {model_name} не поддерживает изображения.\n"
            "Конвертирую изображение в текстовое описание..."
        )
        photo_index = -2 if len(update.message.photo) > 1 else -1
        photo_file = await update.message.photo[photo_index].get_file()
        photo_bytes = await photo_file.download_as_bytearray()
        base64_image = base64.b64encode(photo_bytes).decode("utf-8")
        
        vision_model = next((mid for mid, (_, t, s) in MODELS.items() if s and t == "multimodal"), None)
        if not vision_model:
            await update.message.reply_text("⚠️ Нет доступных моделей для анализа изображений")
            return
            
        description = await get_image_description(update, vision_model, base64_image)
        prompt = f"Описание изображения: {description}\n\nЗапрос пользователя: {caption}"
        await send_openrouter_request(update, context, model_id, prompt)

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка документов и файлов"""
    user_id = update.message.from_user.id
    caption = update.message.caption or "Проанализируй этот документ"

    if user_id not in user_models:
        user_models[user_id] = DEFAULT_MODEL
    
    model_id = user_models[user_id]
    document = update.message.document
    file_name = document.file_name.lower() if document.file_name else "document"
    file_size = document.file_size

    if file_size > MAX_DOCUMENT_SIZE:
        await update.message.reply_text(
            f"⚠️ Размер файла слишком большой ({file_size / 1024 / 1024:.1f} MB). "
            f"Максимальный размер: {MAX_DOCUMENT_SIZE / 1024 / 1024} MB"
        )
        return

    processing_msg = await update.message.reply_text(f"📄 Обрабатываю файл: {file_name}...")

    try:
        file = await context.bot.get_file(document.file_id)
        file_bytes = await file.download_as_bytearray()
        
        if file_name.endswith(('.jpg', '.jpeg', '.png')):
            model_name, model_type, supports_images = MODELS.get(
                model_id, ("Unknown Model", "unknown", False))
            
            if supports_images:
                base64_image = base64.b64encode(file_bytes).decode("utf-8")
                await processing_msg.edit_text(f"🖼️ Анализирую изображение...")
                await send_openrouter_request(update, context, model_id, caption, base64_image)
            else:
                await processing_msg.edit_text("⚠️ Модель не поддерживает изображения. Конвертирую в текст...")
                base64_image = base64.b64encode(file_bytes).decode("utf-8")
                description = await get_image_description(update, "openai/gpt-4.1", base64_image)
                prompt = f"Описание изображения: {description}\n\nЗапрос пользователя: {caption}"
                await send_openrouter_request(update, context, model_id, prompt)
                
        elif file_name.endswith(('.pdf', '.docx', '.txt')):
            await processing_msg.edit_text(f"📝 Извлекаю текст...")
            text = extract_text_from_file(file_bytes, file_name)
            
            if len(text.strip()) < MIN_TEXT_LENGTH:
                raise Exception(f"⚠️ Извлечено мало текста ({len(text)} символов)")
                
            if len(text) > MAX_TEXT_LENGTH:
                text = text[:MAX_TEXT_LENGTH] + "\n\n[Текст обрезан]"
                
            prompt = f"{caption}\n\nСодержимое документа:\n{text}"
            await processing_msg.edit_text(f"🧠 Анализирую текст...")
            await send_openrouter_request(update, context, model_id, prompt)
            
        else:
            await update.message.reply_text("⚠️ Неподдерживаемый формат файла")
            
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {str(e)}")
        logger.error(f"Ошибка обработки файла: {str(e)}")

async def get_html(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправить последний ответ в виде HTML"""
    user_id = update.message.from_user.id
    if user_id not in user_last_responses:
        await update.message.reply_text("ℹ️ Нет сохраненного ответа")
        return

    html_content = convert_to_html(user_last_responses[user_id])
    await context.bot.send_document(
        chat_id=update.effective_chat.id,
        document=BytesIO(html_content.encode('utf-8')),
        filename="response.html"
    )

async def get_markdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправить последний ответ в виде Markdown"""
    user_id = update.message.from_user.id
    if user_id not in user_last_responses:
        await update.message.reply_text("ℹ️ Нет сохраненного ответа")
        return

    markdown_content = convert_to_markdown(user_last_responses[user_id])
    await context.bot.send_document(
        chat_id=update.effective_chat.id,
        document=BytesIO(markdown_content.encode('utf-8')),
        filename="response.md"
    )