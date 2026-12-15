from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('upload/', views.upload_clothes, name='upload_clothes'),
    path('my-wardrobe/', views.my_wardrobe, name='my_wardrobe'),
    path('delete/<int:id>/', views.delete_clothes, name='delete_clothes'),
    path('edit/<int:id>/', views.edit_clothes, name='edit_clothes'),
    path('outfit-suggestions/', views.outfit_suggestions, name='outfit_suggestions'),
    path('test-gemini/', views.test_gemini, name='test_gemini'),
    path(
    'outfit-history/',
    views.outfit_history,
    name='outfit_history'
),
]