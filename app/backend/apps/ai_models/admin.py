from django.contrib import admin
from .models import AIModel, ModelUsage

@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'model_type', 'is_active', 'is_free', 'supports_images', 'created_at')
    list_filter = ('model_type', 'is_active', 'is_free', 'supports_images')
    search_fields = ('name', 'model_id', 'description')
    ordering = ('name',)

@admin.register(ModelUsage)
class ModelUsageAdmin(admin.ModelAdmin):
    list_display = ('user', 'model', 'requests_count', 'tokens_used', 'last_used')
    list_filter = ('model', 'last_used')
    search_fields = ('user__email', 'model__name')
    ordering = ('-last_used',)
