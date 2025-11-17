import time
import logging
import requests
import base64
import io
import json
import os
import sys
from celery import shared_task
from django.conf import settings
from .models import Chat, Message
from apps.ai_models.models import ModelUsage
from PIL import Image
from django.core.files.base import ContentFile
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger('neuroshlyuz')


class OpenRouterAPI:

    def __init__(self):
        self.api_key = settings.OPENROUTER_API_KEY
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://my-app.com",
            "X-Title": "My Image Generator"
        }

    def generate_image(self, prompt: str):
        try:
            logger.info(f"Генерация изображения для промпта: {prompt}")

            payload = {
                "model": "google/gemini-2.5-flash-image-preview",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "modalities": ["image", "text"],
                "stream": True
            }

            logger.info("Отправка запроса к OpenRouter...")
            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=60)

            if response.status_code != 200:
                error_msg = f"Ошибка API: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return None, error_msg

            logger.info("Запрос успешен, обрабатываем ответ...")

            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data = line[6:]
                        if data != '[DONE]':
                            try:
                                chunk = json.loads(data)
                                if chunk.get("choices"):
                                    delta = chunk["choices"][0].get("delta", {})
                                    if delta.get("images"):
                                        logger.info("Найдено изображение в ответе")
                                        for image in delta["images"]:
                                            try:
                                                image_url = image['image_url']['url']
                                                base64_data = image_url.replace('data:image/png;base64,', '')
                                                
                                                decoded_bytes = base64.b64decode(base64_data)
                                                
                                                img = Image.open(io.BytesIO(decoded_bytes))
                                                
                                                if img.mode in ('RGBA', 'LA'):
                                                    background = Image.new('RGB', img.size, (255, 255, 255))
                                                    background.paste(img, mask=img.split()[-1])
                                                    img = background

                                                bio = io.BytesIO()
                                                img.save(bio, "PNG")
                                                bio.seek(0)
                                                
                                                logger.info("Успешно сгенерировано изображение")
                                                return bio, None

                                            except Exception as e:
                                                error_msg = f"Ошибка при обработке изображения: {e}"
                                                logger.error(error_msg)
                                                return None, error_msg

                            except json.JSONDecodeError:
                                continue
                            except Exception as e:
                                error_msg = f"Ошибка при обработке chunk: {str(e)}"
                                logger.error(error_msg)
                                return None, error_msg
            
            return None, "Изображение не найдено в ответе"

        except Exception as e:
            error_msg = f"Ошибка при генерации: {str(e)}"
            logger.error(error_msg)
            return None, error_msg


def generate_image_bytes(prompt: str):
    
    try:
        logger.info(f"Генерация изображения: {prompt}")

        api = OpenRouterAPI()
        image_io, error = api.generate_image(prompt)
        
        if image_io:
            image_bytes = image_io.getvalue()
            image_io.close()
            logger.info(f"Изображение сгенерировано, размер: {len(image_bytes)} байт")
            return image_bytes, None
        else:
            return None, error

    except Exception as e:
        error_msg = f"Ошибка при генерации: {str(e)}"
        logger.error(error_msg)
        return None, error_msg


def process_language_model(chat, user_message, start_time):
    """Обработка языковых моделей с улучшенной обработкой ошибок"""
    try:
        messages = []
        current_message = chat.messages.filter(id=user_message.id).first()
        
        if current_message and current_message.message_type == 'user':
            user_content = current_message.content
            
            max_length = 12000 
            
            if len(user_content) > max_length:
                cut_pos = user_content[:max_length].rfind('. ')
                if cut_pos == -1:
                    cut_pos = user_content[:max_length].rfind('\n\n')
                if cut_pos == -1:
                    cut_pos = max_length
                
                user_content = user_content[:cut_pos + 1] + f"\n\n[текст сокращен с {len(user_content)} до {cut_pos} символов]"
                logger.info(f"Текст обрезан: {len(user_content)} символов")
            
            messages.append({"role": "user", "content": user_content})
        
        model_id = chat.ai_model.model_id
        is_deepseek = 'deepseek/deepseek-v3.2-exp' in model_id.lower()
        
        if is_deepseek:
            timeout = 180  
            max_tokens = 4000  
        else:
            timeout = 120
            max_tokens = min(chat.ai_model.max_tokens, 2000)
        
        logger.info(f"Отправка запроса к {model_id}, timeout: {timeout}s, max_tokens: {max_tokens}")
        
        for attempt in range(3):
            try:
                response = requests.post(
                    url="https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model_id,
                        "messages": messages,
                        "max_tokens": max_tokens,
                        "temperature": 0.7,
                    },
                    timeout=timeout
                )
                
                processing_time = time.time() - start_time
                
                if response.status_code == 200:
                    result = response.json()
                    ai_response = result["choices"][0]["message"]["content"]
                    tokens_used = result.get("usage", {}).get("total_tokens", 0)
                    
                    Message.objects.create(
                        chat=chat,
                        message_type='assistant',
                        content=ai_response,
                        tokens_used=tokens_used,
                        processing_time=processing_time
                    )
                    
                    usage, created = ModelUsage.objects.get_or_create(
                        user=chat.user,
                        model=chat.ai_model,
                        defaults={'requests_count': 0, 'tokens_used': 0}
                    )
                    usage.requests_count += 1
                    usage.tokens_used += tokens_used
                    usage.save()
                    
                    chat.save()
                    
                    logger.info(f"AI ответ обработан для чата {chat.id}, токенов: {tokens_used}")
                    return True
                    
                else:
                    error_msg = f"Ошибка AI API (попытка {attempt + 1}): {response.status_code}"
                    logger.warning(error_msg)
                    
                    if attempt == 2:  
                        Message.objects.create(
                            chat=chat,
                            message_type='system',
                            content=error_msg,
                            processing_time=processing_time
                        )
                        logger.error(f"Ошибка AI API для чата {chat.id}: {response.text}")
                        return False
                    else:
                        time.sleep(2)  
                        continue
                        
            except requests.exceptions.Timeout:
                error_msg = f"Таймаут запроса (попытка {attempt + 1})"
                logger.warning(error_msg)
                
                if attempt == 2:
                    Message.objects.create(
                        chat=chat,
                        message_type='system',
                        content="Таймаут при обработке запроса AI",
                        processing_time=time.time() - start_time
                    )
                    return False
                else:
                    time.sleep(2)
                    continue
                    
            except requests.exceptions.ConnectionError:
                error_msg = f"Ошибка соединения (попытка {attempt + 1})"
                logger.warning(error_msg)
                
                if attempt == 2:
                    Message.objects.create(
                        chat=chat,
                        message_type='system',
                        content="Ошибка сети при подключении к AI",
                        processing_time=time.time() - start_time
                    )
                    return False
                else:
                    time.sleep(2)
                    continue
    
    except Exception as e:
        error_msg = f"Критическая ошибка обработки: {str(e)}"
        logger.error(error_msg)
        try:
            Message.objects.create(
                chat=chat,
                message_type='system',
                content=f"Произошла ошибка при обработке запроса: {str(e)}"
            )
        except:
            pass
        return False
@shared_task
def process_ai_message(chat_id, user_message_id):
    """Асинхронная обработка сообщения AI с поддержкой всех типов моделей"""
    
    try:
        chat = Chat.objects.get(id=chat_id)
        user_message = Message.objects.get(id=user_message_id)
        
        start_time = time.time()
        
        model_type = getattr(chat.ai_model, 'model_type', 'text')
        logger.info(f"Обработка сообщения для модели типа: {model_type}")
        
        success = False
        
        if model_type == "image_generation":
            prompt = user_message.content
            logger.info(f"Генерация изображения для: {prompt}")
            
            image_bytes, error = generate_image_bytes(prompt)
            
            processing_time = time.time() - start_time
            
            if image_bytes:
                message = Message.objects.create(
                    chat=chat,
                    message_type='assistant',
                    content=f"Сгенерировано изображение по запросу: {prompt}",
                    processing_time=processing_time,
                    tokens_used=0
                )
                
                filename = f"{message.id}.png"
                message.image.save(filename, ContentFile(image_bytes))
                message.save()

                logger.info(f"Image saved with ID: {message.id}, filename: {filename}")
                
                if message.image and hasattr(message.image, 'path'):
                    logger.info(f"Изображение сохранено по пути: {message.image.path}")
                    
                    if os.path.exists(message.image.path):
                        file_size = os.path.getsize(message.image.path)
                    else:
                        logger.warning("Файл сохранен в БД, но не найден на диске")
                
                usage, created = ModelUsage.objects.get_or_create(
                    user=chat.user,
                    model=chat.ai_model,
                    defaults={'requests_count': 0, 'tokens_used': 0}
                )
                usage.requests_count += 1
                usage.save()
                
                chat.save()
                logger.info(f"Изображение сгенерировано для чата {chat_id}, ID сообщения: {message.id}")
                success = True
                
            else:
                error_msg = f"Извините, я генерирую только изображения, возможно, я не могу сгенирировать то, что вам нужно"
                Message.objects.create(
                    chat=chat,
                    message_type='system',
                    content=error_msg,
                    processing_time=processing_time
                )
                logger.error(f"{error_msg} для чата {chat_id}")
        
        else:
            success = process_language_model(chat, user_message, start_time)
        
        if success:
            chat.updated_at = datetime.now()
            chat.save()
    
    except Exception as e:
        error_msg = f"Ошибка в process_ai_message для чата {chat_id}: {str(e)}"
        logger.error(error_msg)
        try:
            chat = Chat.objects.get(id=chat_id)
            Message.objects.create(
                chat=chat,
                message_type='system',
                content=f"Произошла ошибка при обработке запроса: {str(e)}"
            )
        except:
            pass