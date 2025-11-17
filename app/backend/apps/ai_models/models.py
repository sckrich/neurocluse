from django.db import models

class AIModel(models.Model):
    """Модель для хранения информации о доступных AI моделях"""
    
    MODEL_TYPES = [
        ('text', 'Текстовая'),
        ('multimodal', 'Мультимодальная'),
        ('image_generation', 'Генерация изображений'),
    ]
    
    name = models.CharField(max_length=200, verbose_name='Название')
    model_id = models.CharField(max_length=200, unique=True, verbose_name='ID модели')
    model_type = models.CharField(max_length=20, choices=MODEL_TYPES, verbose_name='Тип модели')
    description = models.TextField(blank=True, verbose_name='Описание')
    supports_images = models.BooleanField(default=False, verbose_name='Поддержка изображений')
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    is_free = models.BooleanField(default=True, verbose_name='Бесплатная')
    max_tokens = models.IntegerField(default=4000, verbose_name='Максимум токенов')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_models'
        verbose_name = 'AI Модель'
        verbose_name_plural = 'AI Модели'
        ordering = ['name']
    
    def __str__(self):
        return self.name

class ModelUsage(models.Model):
    """Статистика использования моделей"""
    
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='Пользователь')
    model = models.ForeignKey(AIModel, on_delete=models.CASCADE, verbose_name='Модель')
    requests_count = models.IntegerField(default=0, verbose_name='Количество запросов')
    tokens_used = models.IntegerField(default=0, verbose_name='Использовано токенов')
    last_used = models.DateTimeField(auto_now=True, verbose_name='Последнее использование')
    
    class Meta:
        db_table = 'model_usage'
        verbose_name = 'Использование модели'
        verbose_name_plural = 'Использование моделей'
        unique_together = ['user', 'model']
    
    def __str__(self):
        return f"{self.user.email} - {self.model.name}"
