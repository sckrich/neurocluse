from django.contrib import admin
from .models import TelegramUser, TelegramMessage

@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ('telegram_username', 'telegram_id', 'user', 'preferred_model', 'is_active', 'created_at')
    list_filter = ('is_active', 'preferred_model', 'created_at')
    search_fields = ('telegram_username', 'telegram_id', 'user__email')
    ordering = ('-created_at',)

@admin.register(TelegramMessage)
class TelegramMessageAdmin(admin.ModelAdmin):
    list_display = ('telegram_user', 'message_type', 'content_preview', 'ai_model_used', 'processing_time', 'created_at')
    list_filter = ('message_type', 'ai_model_used', 'created_at')
    search_fields = ('telegram_user__telegram_username', 'content')
    ordering = ('-created_at',)
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Содержимое'
