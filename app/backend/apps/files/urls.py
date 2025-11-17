from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.FileUploadView.as_view(), name='file_upload'),
    path('', views.UserFilesView.as_view(), name='user_files'),
    path('<int:file_id>/text/', views.get_file_text, name='file_text'),
]
