from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from .models import AIModel, ModelUsage
from .serializers import AIModelSerializer, ModelUsageSerializer

class AIModelListView(generics.ListAPIView):
    """Список доступных AI моделей"""
    
    queryset = AIModel.objects.filter(is_active=True)
    serializer_class = AIModelSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Получить список доступных AI моделей"
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

@swagger_auto_schema(
    method='get',
    operation_description="Получить статистику использования моделей пользователем"
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_model_usage(request):
    """Статистика использования моделей пользователем"""
    
    usage = ModelUsage.objects.filter(user=request.user).select_related('model')
    serializer = ModelUsageSerializer(usage, many=True)
    return Response(serializer.data)
