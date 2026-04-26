from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    # <int:pk> significa que o URL vai ter um número inteiro
    # por exemplo: /ponto/5/ vai chamar collection_point_detail com pk=5
    path('ponto/<int:pk>/', views.collection_point_detail, name='collection_point_detail'),
    path('reee/', views.reee_info, name='reee_info'),
    path('sobre/', views.about, name='about'),
    path('dados/', views.data_stats, name='data_stats'),
    path('tipos/', views.types, name='types'),
    
    # Autenticação (Login e Registo via JavaScript)
    path('process_login/', views.process_login, name='process_login'),
    path('process_register/', views.process_register, name='process_register'),
    path('logout/', views.logout_user, name='logout'),
    path('ativar/<uidb64>/<token>/', views.activate, name='activate'),
    path('process_contact/', views.process_contact, name='process_contact'),
]