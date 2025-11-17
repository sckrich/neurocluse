from rest_framework import serializers
from .models import AIModel, ModelUsage

class AIModelSerializer(serializers.ModelSerializer):
    """Сериализатор для AI моделей"""
    
    class Meta:
        model = AIModel
        fields = ('id', 'name', 'model_id', 'model_type', 'description', 
                 'supports_images', 'is_active', 'is_free', 'max_tokens')

class ModelUsageSerializer(serializers.ModelSerializer):
    """Сериализатор для статистики использования моделей"""
    
    model = AIModelSerializer(read_only=True)
    
    class Meta:
        model = ModelUsage
        fields = ('model', 'requests_count', 'tokens_used', 'last_used')
