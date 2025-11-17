from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Chat(models.Model):
    """Модель чата"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    title = models.CharField(max_length=200, verbose_name='Название чата')
    ai_model = models.ForeignKey('ai_models.AIModel', on_delete=models.CASCADE, verbose_name='AI Модель')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'chats'
        verbose_name = 'Чат'
        verbose_name_plural = 'Чаты'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"

class Message(models.Model):
    """Модель сообщения в чате"""
    
    MESSAGE_TYPES = [
        ('user', 'Пользователь'),
        ('assistant', 'Ассистент'),
        ('system', 'Система'),
    ]
    
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages', verbose_name='Чат')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, verbose_name='Тип сообщения')
    content = models.TextField(verbose_name='Содержимое')
    
    # Для изображений
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True, verbose_name='Изображение')
    
    # Для файлов
    file = models.ForeignKey('files.UploadedFile', on_delete=models.SET_NULL, blank=True, null=True, verbose_name='Файл')
    
    # Метаданные
    tokens_used = models.IntegerField(default=0, verbose_name='Использовано токенов')
    processing_time = models.FloatField(default=0.0, verbose_name='Время обработки (сек)')
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'messages'
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['created_at']

    def get_image_url(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        return None
    
    def __str__(self):
        return f"{self.chat.title} - {self.message_type} - {self.created_at}"
