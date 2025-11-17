from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

admin.site.site_header = "НЕЙРОШЛЮЗ Администрирование"
admin.site.site_title = "НЕЙРОШЛЮЗ Admin"
admin.site.index_title = "Добро пожаловать в панель администрирования НЕЙРОШЛЮЗ"

schema_view = get_schema_view(
    openapi.Info(
        title="НЕЙРОШЛЮЗ API",
        default_version='v1',
        description="API для платформы НЕЙРОШЛЮЗ - доступ к нейронным сетям",
        terms_of_service="https://www.neuroshlyuz.ru/terms/",
        contact=openapi.Contact(email="contact@neuroshlyuz.ru"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/ai-models/', include('apps.ai_models.urls')),
    path('api/v1/chats/', include('apps.chats.urls')),
    path('api/v1/files/', include('apps.files.urls')),
    
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    
    path('health/', include('apps.core.urls')),
    
    path('', schema_view.with_ui('swagger', cache_timeout=0), name='root-swagger'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
