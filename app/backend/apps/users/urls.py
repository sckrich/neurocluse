from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('vk-auth/', views.vk_auth_view, name='vk_auth'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
]
