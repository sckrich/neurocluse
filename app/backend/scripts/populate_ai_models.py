#!/usr/bin/env python
"""
Скрипт для заполнения базы данных AI моделями
"""
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neuroshlyuz.settings')
django.setup()

from apps.ai_models.models import AIModel

def populate_models():
    """Заполнение базы данных AI моделями"""
    
    models_data = [
        {
            'name': 'Mistral 7B Instruct',
            'model_id': 'mistralai/mistral-7b-instruct:free',
            'model_type': 'text',
            'description': 'Быстрая и эффективная модель для текстовых задач',
            'supports_images': False,
            'is_active': True,
            'is_free': True,
            'max_tokens': 4000,
        },
        {
            'name': 'DeepSeek R1',
            'model_id': 'deepseek/deepseek-r1-0528:free',
            'model_type': 'text',
            'description': 'Продвинутая модель для сложных текстовых задач',
            'supports_images': False,
            'is_active': True,
            'is_free': True,
            'max_tokens': 8000,
        },
        {
            'name': 'OpenAI GPT-4.1',
            'model_id': 'openai/gpt-4.1',
            'model_type': 'multimodal',
            'description': 'Мультимодальная модель с поддержкой изображений',
            'supports_images': True,
            'is_active': True,
            'is_free': False,
            'max_tokens': 8000,
        },
        {
            'name': 'Google Gemini 2.5 Flash Lite',
            'model_id': 'google/gemini-2.5-flash-lite-preview-06-17',
            'model_type': 'multimodal',
            'description': 'Быстрая мультимодальная модель от Google',
            'supports_images': True,
            'is_active': True,
            'is_free': True,
            'max_tokens': 6000,
        },
        {
            'name': 'Kandinsky 3.0',
            'model_id': 'fusionbrain/kandinsky-3',
            'model_type': 'image_generation',
            'description': 'Генерация изображений по текстовому описанию',
            'supports_images': False,
            'is_active': True,
            'is_free': True,
            'max_tokens': 1000,
        },
    ]
    
    for model_data in models_data:
        model, created = AIModel.objects.get_or_create(
            model_id=model_data['model_id'],
            defaults=model_data
        )
        
        if created:
            print(f"✅ Создана модель: {model.name}")
        else:
            print(f"ℹ️  Модель уже существует: {model.name}")
    
    print(f"\n🎉 Обработано {len(models_data)} моделей")

if __name__ == '__main__':
    populate_models()
