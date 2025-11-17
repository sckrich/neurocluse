from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class TelegramUser(models.Model):
    """Модель для связи пользователей с Telegram"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    telegram_id = models.CharField(max_length=50, unique=True, verbose_name='Telegram ID')
    telegram_username = models.CharField(max_length=100, blank=True, null=True, verbose_name='Telegram Username')
    first_name = models.CharField(max_length=150, blank=True, verbose_name='Имя')
    last_name = models.CharField(max_length=150, blank=True, verbose_name='Фамилия')
    
    # Настройки бота
    preferred_model = models.CharField(max_length=100, blank=True, null=True, verbose_name='Предпочитаемая модель')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'telegram_users'
        verbose_name = 'Telegram пользователь'
        verbose_name_plural = 'Telegram пользователи'
    
    def __str__(self):
        return f"{self.telegram_username or self.telegram_id} - {self.user.email}"

class TelegramMessage(models.Model):
    """Модель для логирования сообщений Telegram бота"""
    
    MESSAGE_TYPES = [
        ('text', 'Текст'),
        ('photo', 'Фото'),
        ('document', 'Документ'),
        ('command', 'Команда'),
    ]
    
    telegram_user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, verbose_name='Telegram пользователь')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, verbose_name='Тип сообщения')
    content = models.TextField(verbose_name='Содержимое')
    ai_model_used = models.CharField(max_length=100, blank=True, null=True, verbose_name='Использованная модель')
    processing_time = models.FloatField(default=0.0, verbose_name='Время обработки')
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'telegram_messages'
        verbose_name = 'Telegram сообщение'
        verbose_name_plural = 'Telegram сообщения'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.telegram_user.telegram_username} - {self.message_type} - {self.created_at}"
