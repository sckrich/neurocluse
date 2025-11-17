from django.urls import path
from . import views

urlpatterns = [
    path('', views.ChatListCreateView.as_view(), name='chats_list_create'),
    path('<int:pk>/', views.ChatDetailView.as_view(), name='chat_detail'),
    path('<int:chat_id>/messages/', views.chat_messages, name='chat_messages'),
    path('<int:chat_id>/send/', views.send_message, name='send_message'),
    path('get-or-create/', views.GetOrCreateChatView.as_view(), name='get-or-create-chat'),
    path('history/', views.get_chat_history, name='chat-history'),
    path('debug-auth/', views.debug_auth, name='debug-auth'),
    path('debug-protected/', views.debug_protected, name='debug-protected'),
    path('create-chat/', views.CreateChat.as_view(), name='create-chat'),
]