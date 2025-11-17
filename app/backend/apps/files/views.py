import logging
import os
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import UploadedFile
from .serializers import UploadedFileSerializer, FileUploadSerializer

logger = logging.getLogger('neuroshlyuz')

class FileUploadView(generics.CreateAPIView):
    
    
    serializer_class = FileUploadSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser]
    
    def perform_create(self, serializer):
        file_obj = serializer.save(user=self.request.user)
        
        logger.info(f"Файл сохранен: {file_obj.original_name}, ID: {file_obj.id}")
        
        try:
            from .tasks import extract_text_from_file
            logger.info(f"Запускаем СИНХРОННУЮ обработку для файла {file_obj.id}")
            result = extract_text_from_file(file_obj.id)
            logger.info(f"Результат синхронной обработки: {result}")
            
            file_obj.refresh_from_db
            logger.info(f"Финальный статус: {file_obj.text_extraction_status}")
            logger.info(f"Размер текста: {len(file_obj.extracted_text) if file_obj.extracted_text else 0} символов")
            
        except Exception as e:
            logger.error(f"Ошибка синхронной обработки: {str(e)}", exc_info=True)
    
    @swagger_auto_schema(
        operation_description="Загрузить файл для обработки",
        responses={
            201: openapi.Response('Файл загружен', UploadedFileSerializer),
            400: 'Ошибка валидации'
        }
    )
    def post(self, request, *args, **kwargs):
        logger.info(f"Запрос загрузки файла от {request.user.username}")
        
        if 'file' in request.FILES:
            file = request.FILES['file']
            logger.info(f"Получен файл: {file.name}, размер: {file.size} байт")
            
            if file.size > 20 * 1024 * 1024: 
                logger.error(f"Файл слишком большой: {file.size} байт")
                return Response(
                    {'error': 'Размер файла не должен превышать 20MB'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 201:
            response.data['message'] = 'Файл загружен и обработан'
            response.data['processing_mode'] = 'sync'
        
        return response

class UserFilesView(generics.ListAPIView):
    
    serializer_class = UploadedFileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UploadedFile.objects.filter(user=self.request.user).order_by('-created_at')
    
    @swagger_auto_schema(
        operation_description="Получить список загруженных файлов пользователя",
        responses={
            200: openapi.Response('Список файлов', UploadedFileSerializer(many=True))
        }
    )
    def get(self, request, *args, **kwargs):
        files_count = self.get_queryset().count()
        logger.info(f"Пользователь {request.user.username} запросил список файлов. Найдено: {files_count}")
        return super().get(request, *args, **kwargs)
    
@swagger_auto_schema(
    method='get',
    operation_description="Получить извлеченный текст из файла",
    responses={
        200: openapi.Response('Текст файла'),
        404: 'Файл не найден'
    }
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_file_text(request, file_id):
    try:
        logger.info(f"Запрос текста файла {file_id} от пользователя {request.user.username}")
        
        file = UploadedFile.objects.get(id=file_id, user=request.user)
        
        logger.info(f" Статус файла {file_id}: {file.text_extraction_status}")
        logger.info(f" Размер текста в БД: {len(file.extracted_text) if file.extracted_text else 0} символов")
        
        if file.text_extraction_status in ['failed', 'pending']:
            logger.info(f"Файл {file_id} в статусе {file.text_extraction_status}, запуск синхронной обработки")
            
            try:
                from .tasks import extract_text_from_file
                result = extract_text_from_file(file_id)
                file.refresh_from_db()
                logger.info(f" Результат обработки: {result}")
            except Exception as e:
                logger.error(f" Ошибка обработки: {str(e)}")
        
        response_data = {
            'file_id': file.id,
            'original_name': file.original_name,
            'extraction_status': file.text_extraction_status,
            'extracted_text': file.extracted_text or ''
        }
        
        if file.text_extraction_status == 'failed' or (file.text_extraction_status == 'completed' and not file.extracted_text.strip()):
            response_data['needs_reprocessing'] = True
            response_data['message'] = 'Файл требует повторной обработки'
            
            file_exists = os.path.exists(file.file.path) if file.file else False
            file_size = os.path.getsize(file.file.path) if file_exists else 0
            response_data['debug_info'] = {
                'file_exists': file_exists,
                'file_size_bytes': file_size,
                'db_text_length': len(file.extracted_text) if file.extracted_text else 0
            }
        
        final_text_length = len(file.extracted_text) if file.extracted_text else 0
        logger.info(f"Финальная длина текста: {final_text_length} символов")
        logger.info(f"Финальный статус: {file.text_extraction_status}")
        
        return Response(response_data)
        
    except UploadedFile.DoesNotExist:
        logger.error(f" Файл {file_id} не найден для пользователя {request.user.username}")
        return Response(
            {'error': 'Файл не найден'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка в get_file_text: {str(e)}", exc_info=True)
        return Response(
            {'error': f'Внутренняя ошибка сервера: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@swagger_auto_schema(
    method='post',
    operation_description="Перезапустить обработку файла",
    responses={
        200: openapi.Response('Обработка перезапущена'),
        404: 'Файл не найден'
    }
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reprocess_file(request, file_id):
    """Принудительное переизвлечение текста из файла"""
    logger.info(f"Запрос перезапуска файла {file_id} от пользователя {request.user.username}")
    
    try:
        file = UploadedFile.objects.get(id=file_id, user=request.user)
        logger.info(f"Файл найден: {file.original_name}")
        
        file.text_extraction_status = 'processing'
        file.extracted_text = ''
        file.save()
        
        logger.info(f"Статус сброшен на 'processing'")
        
        try:
            from .tasks import extract_text_from_file
            result = extract_text_from_file(file_id)
            logger.info(f"Результат синхронной обработки: {result}")
            
            file.refresh_from_db()
            
        except Exception as e:
            logger.error(f"Ошибка синхронной обработки: {str(e)}")
        
        return Response({
            'file_id': file.id,
            'original_name': file.original_name,
            'status': file.text_extraction_status,
            'text_length': len(file.extracted_text) if file.extracted_text else 0,
            'message': 'Файл обработан'
        })
        
    except UploadedFile.DoesNotExist:
        logger.error(f"Файл {file_id} не найден")
        return Response({'error': 'Файл не найден'}, status=404)