import logging
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.db import transaction
from django.db import models
from apps.ai_models.models import AIModel
from .models import Chat, Message
from .serializers import (
    ChatSerializer, 
    ChatCreateSerializer, 
    MessageSerializer,
    MessageCreateSerializer,
    ChatHistorySerializer
)
from .tasks import process_ai_message

logger = logging.getLogger('neuroshlyuz')

class GetOrCreateChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'ai_model_id': openapi.Schema(type=openapi.TYPE_INTEGER),
            },
            required=['ai_model_id']
        )
    )
    def post(self, request):
        """Получение существующего чата с моделью или создание нового"""
        ai_model_id = request.data.get('ai_model_id')
        print(f"Пользователь {request.user} запрашивает чат с ai_model_id: {ai_model_id}")

        if not ai_model_id:
            return Response(
                {'error': 'ai_model_id обязателен'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Поиск существующего чата
        existing_chat = Chat.objects.filter(
            user=request.user,
            ai_model_id=ai_model_id
        ).first()

        if existing_chat:
            print(f"Пользователь {request.user} запрашивает чат с ai_model_id: {ai_model_id}")
            serializer = ChatSerializer(existing_chat)
            return Response(serializer.data)

        # Создание нового чата
        try:
            ai_model = AIModel.objects.get(id=ai_model_id, is_active=True)
        except AIModel.DoesNotExist:
            return Response(
                {'error': 'Модель не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        chat = Chat.objects.create(
            user=request.user,
            title=f"Чат с {ai_model.name}",
            ai_model=ai_model
        )

        serializer = ChatSerializer(chat)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
class CreateChat(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'ai_model_id': openapi.Schema(type=openapi.TYPE_INTEGER),
            },
            required=['ai_model_id']
        )
    )
    def post(self, request):
        """Создание нового чата"""
        ai_model_id = request.data.get('ai_model_id')
        try:
            ai_model = AIModel.objects.get(id=ai_model_id, is_active=True)
        except AIModel.DoesNotExist:
            return Response(
                {'error': 'Модель не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        chat = Chat.objects.create(
            user=request.user,
            title=f"Чат с {ai_model.name}",
            ai_model=ai_model
        )

        serializer = ChatSerializer(chat)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@swagger_auto_schema(
    method='post',
    operation_description="Получить или создать чат с моделью",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={
            'ai_model_id': openapi.Schema(type=openapi.TYPE_INTEGER),
            },
            required=['ai_model_id']
            )
        )
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def get_or_create_chat(request):
    """Получение существующего чата с моделью или создание нового"""

    ai_model_id = request.data.get('ai_model_id')
    print(f"Пользователь {request.user} запрашивает чат с ai_model_id: {ai_model_id}")

    if not ai_model_id:
        return Response(
            {'error': 'ai_model_id обязателен'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    existing_chat = Chat.objects.filter(
        user=request.user,
        ai_model_id=ai_model_id
    ).first()

    if existing_chat:
        serializer = ChatSerializer(existing_chat)
        return Response(serializer.data)

    # Создание нового чата
    try:
        ai_model = AIModel.objects.get(id=ai_model_id, is_active=True)
    except AIModel.DoesNotExist:
        return Response(
            {'error': 'Модель не найдена'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    chat = Chat.objects.create(
        user=request.user,
        title=f"Чат с {ai_model.name}",
        ai_model=ai_model
    )

    serializer = ChatSerializer(chat)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

class ChatListCreateView(generics.ListCreateAPIView):
    """Список чатов пользователя и создание нового чата"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Chat.objects.none()
        return Chat.objects.filter(user=self.request.user).select_related('ai_model')
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ChatCreateSerializer
        return ChatSerializer
    
    @swagger_auto_schema(
        operation_description="Получить список чатов пользователя"
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @swagger_auto_schema(
        operation_description="Создать новый чат",
        request_body=ChatCreateSerializer
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class ChatDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Детали чата, обновление и удаление"""
    
    serializer_class = ChatSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Chat.objects.none()
        return Chat.objects.filter(user=self.request.user).select_related('ai_model').prefetch_related('messages')

@swagger_auto_schema(
    method='post',
    operation_description="Отправить сообщение в чат",
    request_body=MessageCreateSerializer,
    responses={
        201: openapi.Response(
            description="Сообщение отправлено",
            schema=MessageSerializer
        )
    }
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_message(request, chat_id):
    """Отправка сообщения в чат"""

    print("📨 Получен запрос на отправку сообщения")
    print(f"📝 Данные: {request.data}")
    print(f"🔍 Chat ID: {chat_id}")
    
    try:
        chat = Chat.objects.get(id=chat_id, user=request.user)
    except Chat.DoesNotExist:
        return Response(
            {'error': 'Чат не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = MessageCreateSerializer(
        data=request.data, 
        context={'chat': chat}
    )
    serializer.is_valid(raise_exception=True)
    
    user_message = serializer.save()
    
    process_ai_message.delay(chat.id, user_message.id)
    # process_ai_message(chat.id, user_message.id)

    print(f"Сообщение отправлено в чат {chat_id} пользователем {request.user.email}")
    
    return Response(
        MessageSerializer(user_message).data, 
        status=status.HTTP_201_CREATED
    )

@swagger_auto_schema(
    method='get',
    operation_description="Получить сообщения чата",
    manual_parameters=[
        openapi.Parameter(
            'page',
            openapi.IN_QUERY,
            description="Номер страницы",
            type=openapi.TYPE_INTEGER
            ),
            openapi.Parameter(
                'page_size',
                openapi.IN_QUERY,
                description="Рзамер страницы (max 100)",
                type=openapi.TYPE_INTEGER
                )
        ]
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def chat_messages(request, chat_id):
    """Получение сообщений чата"""
    
    try:
        chat = Chat.objects.get(id=chat_id, user=request.user)
    except Chat.DoesNotExist:
        return Response(
            {'error': 'Чат не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    message_type = request.GET.get('type')
    messages = chat.messages.all().order_by('created_at')

    if message_type:
        messages = messages.filter(message_type=message_type)

    page_size = min(int(request.GET.get('page_size', 50)), 100)
    paginator = PageNumberPagination()
    paginator.page_size = page_size

    page = paginator.paginate_queryset(messages, request)
    serializer = MessageSerializer(page, many=True)
    
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_chat_history(request):
    """Получить историю чатов пользователя с фильтрацией"""
    try:
        # Безопасный способ - используем request.user напрямую в фильтре
        chats = Chat.objects.filter(user=request.user).select_related('ai_model').prefetch_related('messages')
        
        # Остальной код без изменений...
        model_type = request.GET.get('model_type')
        if model_type:
            chats = chats.filter(ai_model__model_type=model_type)
        
        ai_model_id = request.GET.get('ai_model_id')
        if ai_model_id:
            chats = chats.filter(ai_model_id=ai_model_id)
        
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        if date_from:
            chats = chats.filter(updated_at__gte=date_from)
        if date_to:
            chats = chats.filter(updated_at__lte=date_to)
        
        search = request.GET.get('search')
        if search:
            chats = chats.filter(
                models.Q(title__icontains=search) |
                models.Q(messages__content__icontains=search)
            ).distinct()
        
        sort = request.GET.get('sort', '-updated_at')
        chats = chats.order_by(sort)
        
        page_size = min(int(request.GET.get('page_size', 20)), 100)
        page = int(request.GET.get('page', 1))
        
        start_index = (page - 1) * page_size
        end_index = start_index + page_size
        
        paginated_chats = chats[start_index:end_index]
        
        serializer = ChatHistorySerializer(paginated_chats, many=True)
        
        return Response({
            'chats': serializer.data,
            'total_count': chats.count(),
            'page': page,
            'page_size': page_size,
            'total_pages': (chats.count() + page_size - 1) // page_size
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Ошибка получения истории чатов: {str(e)}")
        return Response(
            {'error': 'Внутренняя ошибка сервера'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
from rest_framework.authtoken.models import Token

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def debug_auth(request):
    """Отладочная информация об аутентификации"""
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    user = request.user
    
    return Response({
        'auth_header': auth_header,
        'user': str(user),
        'user_id': getattr(user, 'id', None),
        'is_authenticated': user.is_authenticated,
        'auth_classes': [str(cls) for cls in request.authenticators] if hasattr(request, 'authenticators') else []
    })

@api_view(['GET'])  
@permission_classes([permissions.IsAuthenticated])
def debug_protected(request):
    """Защищенный эндпоинт для теста"""
    return Response({
        'message': 'Успешная авторизация!',
        'user_id': request.user.id,
        'email': request.user.email
    })