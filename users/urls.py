from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('ariza-bildirimi/', views.ariza_bildirimi_olustur, name='ariza_bildirimi_olustur'),
    path('ariza-bildirimleri/', views.ariza_bildirimi_listesi, name='ariza_bildirimi_listesi'),
    path('ariza-bildirimi/<int:pk>/', views.ariza_bildirimi_detay, name='ariza_bildirimi_detay'),
] 