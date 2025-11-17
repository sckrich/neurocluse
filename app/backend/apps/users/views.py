import requests
import logging
from django.conf import settings
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import User
from .serializers import (
    UserRegistrationSerializer, 
    UserLoginSerializer, 
    UserProfileSerializer,
    VKAuthSerializer
)

logger = logging.getLogger('neuroshlyuz')

class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя"""
    
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    @swagger_auto_schema(
        operation_description="Регистрация нового пользователя",
        responses={
            201: openapi.Response(
                description="Пользователь успешно зарегистрирован",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'user': openapi.Schema(type=openapi.TYPE_OBJECT),
                        'token': openapi.Schema(type=openapi.TYPE_STRING),
                    }
                )
            )
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        token, created = Token.objects.get_or_create(user=user)
        
        logger.info(f"Новый пользователь зарегистрирован: {user.email}")
        
        return Response({
            'user': UserProfileSerializer(user).data,
            'token': token.key
        }, status=status.HTTP_201_CREATED)

@swagger_auto_schema(
    method='post',
    request_body=UserLoginSerializer,
    responses={
        200: openapi.Response(
            description="Успешный вход",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'user': openapi.Schema(type=openapi.TYPE_OBJECT),
                    'token': openapi.Schema(type=openapi.TYPE_STRING),
                }
            )
        )
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    """Вход пользователя"""
    
    serializer = UserLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = serializer.validated_data['user']
    token, created = Token.objects.get_or_create(user=user)
    
    logger.info(f"Пользователь вошел в систему: {user.email}")
    
    return Response({
        'user': UserProfileSerializer(user).data,
        'token': token.key
    })

@swagger_auto_schema(
    method='post',
    request_body=VKAuthSerializer,
    responses={
        200: openapi.Response(
            description="Успешная авторизация через VK",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'user': openapi.Schema(type=openapi.TYPE_OBJECT),
                    'token': openapi.Schema(type=openapi.TYPE_STRING),
                }
            )
        )
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def vk_auth_view(request):
    """Авторизация через VK"""
    
    serializer = VKAuthSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    code = serializer.validated_data['code']
    redirect_uri = serializer.validated_data['redirect_uri']
    
    token_url = 'https://oauth.vk.com/access_token'
    token_params = {
        'client_id': settings.VK_APP_ID,
        'client_secret': settings.VK_APP_SECRET,
        'redirect_uri': redirect_uri,
        'code': code
    }
    
    try:
        token_response = requests.get(token_url, params=token_params)
        token_data = token_response.json()
        
        if 'error' in token_data:
            return Response(
                {'error': 'Ошибка авторизации VK'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        access_token = token_data['access_token']
        vk_user_id = token_data['user_id']
        
        user_info_url = 'https://api.vk.com/method/users.get'
        user_info_params = {
            'user_ids': vk_user_id,
            'fields': 'first_name,last_name,email,photo_200',
            'access_token': access_token,
            'v': '5.131'
        }
        
        user_info_response = requests.get(user_info_url, params=user_info_params)
        user_info_data = user_info_response.json()
        
        if 'error' in user_info_data:
            return Response(
                {'error': 'Ошибка получения данных пользователя VK'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        vk_user = user_info_data['response'][0]
        
        user, created = User.objects.get_or_create(
            vk_id=str(vk_user_id),
            defaults={
                'username': f"vk_{vk_user_id}",
                'first_name': vk_user.get('first_name', ''),
                'last_name': vk_user.get('last_name', ''),
                'email': vk_user.get('email', f"vk_{vk_user_id}@vk.com"),
            }
        )
        
        token, created = Token.objects.get_or_create(user=user)
        
        logger.info(f"VK авторизация: {user.email}")
        
        return Response({
            'user': UserProfileSerializer(user).data,
            'token': token.key
        })
        
    except Exception as e:
        logger.error(f"Ошибка VK авторизации: {str(e)}")
        return Response(
            {'error': 'Внутренняя ошибка сервера'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

class ProfileView(generics.RetrieveUpdateAPIView):
    """Просмотр и редактирование профиля"""
    
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user

@api_view(['POST'])
def logout_view(request):
    """Выход пользователя"""
    
    try:
        request.user.auth_token.delete()
        logger.info(f"Пользователь вышел из системы: {request.user.email}")
        return Response({'message': 'Успешный выход'})
    except:
        return Response({'error': 'Ошибка выхода'}, status=status.HTTP_400_BAD_REQUEST)
