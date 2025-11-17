from django.urls import path
from . import views

urlpatterns = [
    path('', views.AIModelListView.as_view(), name='ai_models_list'),
    path('usage/', views.user_model_usage, name='user_model_usage'),
    
]
