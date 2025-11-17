from rest_framework import serializers
from .models import UploadedFile

class UploadedFileSerializer(serializers.ModelSerializer):
    """Сериализатор для загруженных файлов"""
    
    class Meta:
        model = UploadedFile
        fields = ('id', 'original_name', 'file_type', 'file_size', 
                 'text_extraction_status', 'created_at')

class FileUploadSerializer(serializers.ModelSerializer):
    """Сериализатор для загрузки файлов"""
    
    class Meta:
        model = UploadedFile
        fields = ('file',)
    
    def create(self, validated_data):
        file = validated_data['file']
        
        uploaded_file = UploadedFile(
            user=self.context['request'].user,
            file=file,
            original_name=file.name,
            file_size=file.size
        )
        
        uploaded_file.file_type = uploaded_file.determine_file_type()
        uploaded_file.save()
        
        from .tasks import extract_text_from_file
        extract_text_from_file.delay(uploaded_file.id)
        
        return uploaded_file
