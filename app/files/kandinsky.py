import requests
import json
import base64
import io
import os
from datetime import datetime
from PIL import Image
from config import OPENROUTER_API_KEY
from telegram import Update

import logging

# ПРИНУДИТЕЛЬНАЯ НАСТРОЙКА ЛОГИРОВАНИЯ ДО ВСЕГО ОСТАЛЬНОГО
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/debug.log', mode='w'),  # Перезаписываем файл
        logging.StreamHandler()
    ]
)

# СОЗДАЕМ ЛОГГЕР ПРАВИЛЬНО
logger = logging.getLogger(__name__)

# ПРИНУДИТЕЛЬНЫЕ ПРОВЕРКИ СРАЗУ
print("=== ПРЯМОЙ ВЫВОД В КОНСОЛЬ ===")
print(f"Текущая директория: {os.getcwd()}")
print(f"Содержимое текущей директории: {os.listdir('.')}")

logger.info("=== ЛОГГЕР ЗАПУЩЕН ===")
logger.info(f"Текущая директория: {os.getcwd()}")

# Функция для проверки файловой системы
def debug_system():
    """Принудительная отладка системы"""
    print("=== DEBUG SYSTEM START ===")
    
    # Проверяем разные пути с акцентом на backend/media
    test_paths = [
        '/app/backend/media',
        '/app/backend/media/generated_images',
        '/app/media',
        '/app/media/generated_images',
        './media',
        './media/generated_images',
        '/tmp'
    ]
    
    for path in test_paths:
        try:
            os.makedirs(path, exist_ok=True)
            test_file = os.path.join(path, 'test_write.txt')
            with open(test_file, 'w') as f:
                f.write(f"Test {datetime.now()}")
            print(f"✅ УСПЕХ: {test_file}")
            
            # Проверяем чтение
            with open(test_file, 'r') as f:
                content = f.read()
                print(f"✅ ПРОЧИТАНО: {content}")
                
        except Exception as e:
            print(f"❌ ОШИБКА {path}: {e}")
    
    print("=== DEBUG SYSTEM END ===")

# ВЫЗЫВАЕМ ОТЛАДКУ СРАЗУ
debug_system()

class OpenRouterAPI:
    """Класс для работы с OpenRouter API для генерации изображений"""

    def __init__(self):
        print("=== ИНИЦИАЛИЗАЦИЯ OpenRouterAPI ===")
        self.api_key = OPENROUTER_API_KEY
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://my-app.com",
            "X-Title": "My Image Generator"
        }

    def generate_image(self, prompt: str):
        """Генерация изображения по текстовому описанию через OpenRouter"""
        try:
            logger.info(f"Начинаем генерацию изображения для промпта: {prompt}")

            payload = {
                "model": "google/gemini-2.5-flash-image-preview",  # Рабочая модель
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "modalities": ["image", "text"],  # Важный параметр
                "stream": True  # Включаем streaming
            }

            logger.info("Отправляем запрос к OpenRouter...")
            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=60)

            if response.status_code != 200:
                error_msg = f"Ошибка API: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return None, error_msg

            logger.info("Запрос успешен, обрабатываем stream ответ...")

            # Обрабатываем streaming ответ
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
                                                logger.info(f"Декодировано байт: {len(decoded_bytes)}")
                                                
                                                img = Image.open(io.BytesIO(decoded_bytes))
                                                logger.info(f"Изображение открыто: {img.size}, {img.mode}")
                                                
                                                if img.mode in ('RGBA', 'LA'):
                                                    background = Image.new('RGB', img.size, (255, 255, 255))
                                                    background.paste(img, mask=img.split()[-1])
                                                    img = background
                                                    logger.info("Конвертировано из RGBA в RGB")

                                                bio = io.BytesIO()
                                                img.save(bio, "PNG")  # Сохраняем как PNG
                                                bio.seek(0)
                                                
                                                logger.info("✅ Успешно сгенерировано изображение")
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

def ensure_directory(directory_path):
    """Создает директорию если она не существует"""
    print(f"ensure_directory: {directory_path}")
    try:
        if not os.path.exists(directory_path):
            os.makedirs(directory_path, exist_ok=True)
            print(f"✅ Создана директория: {directory_path}")
        else:
            print(f"✅ Директория уже существует: {directory_path}")
            
        # Проверяем права на запись
        test_file = os.path.join(directory_path, 'write_test.txt')
        with open(test_file, 'w') as f:
            f.write(f"Write test {datetime.now()}")
        os.remove(test_file)
        print(f"✅ Права на запись в {directory_path} подтверждены")
        
    except Exception as e:
        print(f"❌ Ошибка с директорией {directory_path}: {e}")

def save_image_with_id(image_bytes, message_id, file_extension="png"):
    print(f"=== СОХРАНЕНИЕ ИЗОБРАЖЕНИЯ message_id={message_id} ===")
    print(f"Размер данных: {len(image_bytes)} байт")

    try:
        # Основной путь - app/backend/media/generated_images
        possible_paths = [
            '/app/backend/media/generated_images',  # Основной путь
            '/app/backend/media',                   # Резервный путь
            '/app/media/generated_images',          # Альтернативный путь
            './media/generated_images',             # Относительный путь
            '/tmp/generated_images'                 # Временный путь
        ]
        
        for images_folder in possible_paths:
            try:
                print(f"🔄 Пробуем путь: {images_folder}")
                ensure_directory(images_folder)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"image_{message_id}_{timestamp}.{file_extension}"
                file_path = os.path.join(images_folder, filename)
                
                print(f"💾 Сохраняем в: {file_path}")
                with open(file_path, 'wb') as f:
                    f.write(image_bytes)
                
                # Проверяем что файл создан и читаем
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    print(f"✅ УСПЕХ: Файл сохранен {file_path} ({file_size} байт)")
                    
                    # Дополнительная проверка - пробуем прочитать
                    with open(file_path, 'rb') as f:
                        read_bytes = f.read()
                        if len(read_bytes) == len(image_bytes):
                            print(f"✅ ПРОВЕРКА: Файл успешно прочитан, размер совпадает")
                        else:
                            print(f"⚠️ ПРЕДУПРЕЖДЕНИЕ: Размер файла не совпадает")
                    
                    logger.info(f"✅ Изображение сохранено: {file_path}")
                    return file_path
                else:
                    print(f"❌ Файл не создан: {file_path}")
                    
            except Exception as e:
                print(f"❌ Ошибка с путем {images_folder}: {e}")
                continue
        
        print("❌ Все пути не сработали")
        return None
        
    except Exception as e:
        print(f"❌ Критическая ошибка сохранения: {e}")
        logger.error(f"❌ Ошибка сохранения изображения: {str(e)}")
        return None

def generate_image_bytes(prompt: str):
    """Генерация изображения и возврат в виде bytes"""
    print(f"=== GENERATE_IMAGE_BYTES: {prompt} ===")
    try:
        logger.info(f"Генерация изображения: {prompt}")

        api = OpenRouterAPI()
        image_io, error = api.generate_image(prompt)
        
        if image_io:
            image_bytes = image_io.getvalue()
            image_io.close()
            logger.info(f"✅ Изображение сгенерировано, размер: {len(image_bytes)} байт")
            return image_bytes, None
        else:
            return None, error

    except Exception as e:
        error_msg = f"Ошибка при генерации: {str(e)}"
        logger.error(error_msg)
        return None, error_msg

# Дополнительная функция для прямой генерации и сохранения
def generate_and_save_image(prompt: str, message_id: int = None):
    """Генерация изображения и его сохранение"""
    print(f"=== GENERATE_AND_SAVE_IMAGE: {prompt} ===")
    
    image_bytes, error = generate_image_bytes(prompt)
    
    if image_bytes:
        if message_id is None:
            message_id = int(datetime.now().timestamp())
        
        file_path = save_image_with_id(image_bytes, message_id, "png")
        return file_path, None
    else:
        return None, error

# Функция для получения относительного пути (для веб-доступа)
def get_relative_image_path(full_path: str) -> str:
    """Преобразует абсолютный путь в относительный для веб-доступа"""
    if full_path and os.path.exists(full_path):
        # Пытаемся извлечь путь относительно /app/backend/media
        if '/app/backend/media/' in full_path:
            return full_path.split('/app/backend/media/')[-1]
        elif '/backend/media/' in full_path:
            return full_path.split('/backend/media/')[-1]
        else:
            return os.path.basename(full_path)
    return None

# ПРИНУДИТЕЛЬНЫЙ ТЕСТ ПРИ ИМПОРТЕ
print("=== МОДУЛЬ image_generator ЗАГРУЖЕН ===")
logger.info("=== МОДУЛЬ image_generator ЗАГРУЖЕН ===")

# Тестируем если файл запущен напрямую
if __name__ == "__main__":
    print("=== ТЕСТИРОВАНИЕ МОДУЛЯ ===")
    test_prompt = "красивая машина в горах"
    
    image_bytes, error = generate_image_bytes(test_prompt)
    if image_bytes:
        print(f"✅ Тест пройден! Получено {len(image_bytes)} байт")
        
        # Сохраняем тестовое изображение
        test_path = save_image_with_id(image_bytes, "test", "png")
        if test_path:
            print(f"✅ Тестовое изображение сохранено: {test_path}")
            
            # Показываем относительный путь
            relative_path = get_relative_image_path(test_path)
            print(f"📁 Относительный путь: {relative_path}")
        else:
            print("❌ Не удалось сохранить тестовое изображение")
    else:
        print(f"❌ Тест не пройден: {error}")