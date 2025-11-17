from rest_framework import serializers
from .models import Chat, Message
from apps.ai_models.serializers import AIModelSerializer
from apps.files.serializers import UploadedFileSerializer

class MessageSerializer(serializers.ModelSerializer):
    """Сериализатор для сообщений"""
    
    file = UploadedFileSerializer(read_only=True)
    role = serializers.SerializerMethodField()
    
    class Meta:
        model = Message
        fields = ('id', 'role', 'message_type', 'content', 'image', 'file', 
                 'tokens_used', 'processing_time', 'created_at')
        
    def get_role(self, obj):
        role_map = {
            'user': 'user',
            'assistant': 'assistant',
            'system': 'system'
            }
        return role_map.get(obj.message_type, 'user')

class ChatSerializer(serializers.ModelSerializer):
    """Сериализатор для чатов"""
    
    ai_model = AIModelSerializer(read_only=True)
    messages = MessageSerializer(many=True, read_only=True)
    messages_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Chat
        fields = ('id', 'title', 'ai_model', 'messages', 'messages_count', 
                 'created_at', 'updated_at')
    
    def get_messages_count(self, obj):
        return obj.messages.count()

class ChatCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания чата"""
    
    ai_model_id = serializers.IntegerField()
    
    class Meta:
        model = Chat
        fields = ('title', 'ai_model_id')
    
    def create(self, validated_data):
        ai_model_id = validated_data.pop('ai_model_id')
        validated_data['ai_model_id'] = ai_model_id
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class MessageCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания сообщения"""
    
    class Meta:
        model = Message
        fields = ('content', 'image')
    
    def create(self, validated_data):
        validated_data['message_type'] = 'user'
        validated_data['chat'] = self.context['chat']
        return super().create(validated_data)
    
class ChatHistorySerializer(serializers.ModelSerializer):
    """Сериализатор для истории чатов"""
    
    ai_model_name = serializers.CharField(source='ai_model.name', read_only=True)
    ai_model_type = serializers.CharField(source='ai_model.model_type', read_only=True)
    last_message = serializers.SerializerMethodField()
    last_message_time = serializers.DateTimeField(source='updated_at', read_only=True)
    messages_count = serializers.SerializerMethodField()
    preview_image = serializers.SerializerMethodField()
    
    class Meta:
        model = Chat
        fields = (
            'id', 
            'title', 
            'ai_model_name',
            'ai_model_type',
            'last_message',
            'last_message_time', 
            'messages_count',
            'preview_image',
            'created_at',
            'updated_at'
        )
    
    def get_last_message(self, obj):
        last_message = obj.messages.order_by('-created_at').first()
        if last_message:
            content = last_message.content
            if len(content) > 100:
                return content[:100] + '...'
            return content
        return "Нет сообщений"
    
    def get_messages_count(self, obj):
        return obj.messages.count()
    
    def get_preview_image(self, obj):
        message_with_image = obj.messages.filter(image__isnull=False).first()
        if message_with_image and message_with_image.image:
            return message_with_image.image.url
        return None