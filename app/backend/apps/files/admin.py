from django.contrib import admin
from .models import UploadedFile

@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ('original_name', 'user', 'file_type', 'file_size_mb', 'text_extraction_status', 'created_at')
    list_filter = ('file_type', 'text_extraction_status', 'created_at')
    search_fields = ('original_name', 'user__email')
    ordering = ('-created_at',)
    readonly_fields = ('file_size', 'created_at')
    
    def file_size_mb(self, obj):
        return f"{obj.file_size / 1024 / 1024:.2f} MB"
    file_size_mb.short_description = 'Размер файла'
