from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import logging

logger = logging.getLogger('neuroshlyuz')

@csrf_exempt
def health_check(request):
    """Проверка состояния сервиса"""
    logger.info("Health check запрос")
    return JsonResponse({
        'status': 'ok',
        'service': 'neuroshlyuz-backend',
        'version': '1.0.0',
        'message': 'Сервис работает нормально'
    })
