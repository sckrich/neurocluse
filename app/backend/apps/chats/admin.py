from django.contrib import admin
from .models import Chat, Message

@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'ai_model', 'created_at', 'updated_at')
    list_filter = ('ai_model', 'created_at')
    search_fields = ('title', 'user__email')
    ordering = ('-updated_at',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('chat', 'message_type', 'content_preview', 'tokens_used', 'created_at')
    list_filter = ('message_type', 'created_at')
    search_fields = ('chat__title', 'content')
    ordering = ('-created_at',)
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Содержимое'
