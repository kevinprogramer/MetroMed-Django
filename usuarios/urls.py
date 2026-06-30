from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('', views.home, name='home'),
    path('users/', views.user_list, name='user_list'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:pk>/update/', views.user_update, name='user_update'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),
    path('users/export/csv/', views.user_export_csv, name='user_export_csv'),
    
    # Funciones de Usuario Regular
    path('billetera/', views.billetera, name='billetera'),
    path('viajes/', views.planificador_viajes, name='viajes'),
    path('historial/', views.historial, name='historial'),
    path('perfil/', views.mi_perfil, name='mi_perfil'),
]
