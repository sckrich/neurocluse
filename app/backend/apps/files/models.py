import os
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

def user_file_path(instance, filename):
    """Путь для загрузки файлов пользователя"""
    return f'user_files/{instance.user.id}/{filename}'

class UploadedFile(models.Model):
    """Модель для загруженных файлов"""
    
    FILE_TYPES = [
        ('pdf', 'PDF'),
        ('docx', 'DOCX'),
        ('xlsx', 'XLSX'),
        ('txt', 'TXT'),
        ('image', 'Изображение'),
        ('other', 'Другое'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    file = models.FileField(upload_to=user_file_path, verbose_name='Файл')
    original_name = models.CharField(max_length=255, verbose_name='Оригинальное имя')
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, verbose_name='Тип файла')
    file_size = models.IntegerField(verbose_name='Размер файла (байт)')
    
    # Извлеченный текст
    extracted_text = models.TextField(blank=True, verbose_name='Извлеченный текст')
    text_extraction_status = models.CharField(
        max_length=20, 
        choices=[
            ('pending', 'Ожидает'),
            ('processing', 'Обрабатывается'),
            ('completed', 'Завершено'),
            ('failed', 'Ошибка'),
        ],
        default='pending',
        verbose_name='Статус извлечения текста'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'uploaded_files'
        verbose_name = 'Загруженный файл'
        verbose_name_plural = 'Загруженные файлы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.original_name} - {self.user.email}"
    
    def get_file_extension(self):
        return os.path.splitext(self.original_name)[1].lower()
    
    def determine_file_type(self):
        """Определяет тип файла по расширению"""
        ext = self.get_file_extension()
        
        if ext == '.pdf':
            return 'pdf'
        elif ext == '.docx':
            return 'docx'
        elif ext in ['.xlsx', '.xls']:
            return 'xlsx'
        elif ext == '.txt':
            return 'txt'
        elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            return 'image'
        else:
            return 'other'
