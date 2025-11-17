import base64
import requests
import re
import json
import time
import random
import logging
from config import OPENROUTER_API_KEY, MODELS, MAX_RETRIES, MAX_TEXT_LENGTH
from converter import convert_to_html
from telegram import Update
from user_data import user_models, user_last_responses

logger = logging.getLogger(__name__)

async def send_openrouter_request(
    update: Update, model_id: str, prompt: str, image_base64: str = None
):
    from handlers import user_last_responses
    """Отправка запроса в OpenRouter API с улучшенной обработкой"""
    user_id = Update.message.from_user.id
    is_multimodal = image_base64 is not None
    retry_count = 0
    
    while retry_count < MAX_RETRIES:
        try:
            messages = [{"role": "user", "content": []}]
            messages[0]["content"].append({"type": "text", "text": prompt})

            if image_base64:
                messages[0]["content"].append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
                })

            request_data = {
                "model": model_id,
                "messages": messages,
                "max_tokens": 8000,
                "response_format": {"type": "text"}
            }

            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
                json=request_data,
                timeout=180,
            )

            if response.status_code == 200:
                result = response.json()
                ai_response = result["choices"][0]["message"]["content"]
                
                user_last_responses[user_id] = ai_response

                formatted_response = format_response(ai_response)
                await send_formatted_response(update, formatted_response)
                return
            
            elif response.status_code == 429:
                retry_count += 1
                await handle_rate_limit(update, model_id, is_multimodal)
                continue
                
            else:
                error_msg = f"API error ({response.status_code}): {response.text[:200]}"
                await update.message.reply_text(error_msg)
                return

        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {str(e)}")
            logger.error(f"Ошибка запроса: {str(e)}")
            return
    
    await update.message.reply_text("⚠️ Не удалось обработать запрос после нескольких попыток")

async def handle_rate_limit(update: Update, current_model: str, is_multimodal: bool):
    """Обработка ограничения запросов"""
    new_model_id = get_alternative_model(current_model, is_multimodal)
    user_id = update.message.from_user.id
    user_models[user_id] = new_model_id
    
    model_name = next((name for mid, (name, _, _) in MODELS.items() if mid == new_model_id), "GPT-3.5 Turbo")
    await update.message.reply_text(
        f"⚠️ Превышен лимит запросов. Переключаюсь на модель: {model_name}..."
    )
    time.sleep(2)

def get_alternative_model(current_model: str, is_multimodal: bool) -> str:
    """Возвращает альтернативную модель того же типа"""
    same_type_models = [
        mid for mid, (_, mtype, supports) in MODELS.items()
        if (mtype == "multimodal" if is_multimodal else mtype == "text")
        and mid != current_model
        and "kandinsky" not in mid
    ]
    return random.choice(same_type_models) if same_type_models else "openai/gpt-3.5-turbo"

def format_response(text: str) -> str:
    """Форматирование ответа в Markdown"""
    text = re.sub(r'(\d+\.)\s+', r'\1 ', text)
    text = re.sub(r'-\s+', '- ', text)
    return text

async def send_formatted_response(update: Update, text: str):
    """Отправка форматированного ответа"""
    if len(text) <= 4000:
        await update.message.reply_markdown_v2(text)
    else:
        parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
        for i, part in enumerate(parts):
            await update.message.reply_markdown_v2(
                f"*Часть {i+1}/{len(parts)}:*\n\n{part}"
            )