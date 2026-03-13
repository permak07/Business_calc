from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    
    # Проекты
    path('projects/', views.project_list, name='project_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    
    # Клиенты
    path('projects/<int:project_id>/clients/', views.client_list, name='client_list'),
    path('projects/<int:project_id>/clients/create/', views.client_create, name='client_create'),
    path('clients/<int:pk>/', views.client_detail, name='client_detail'),
    
    # Расчёты
    path('clients/<int:client_id>/add_calculation/', views.add_calculation, name='add_calculation'),
    
    # Оплата
    path('payment/create/', views.create_payment, name='create_payment'),
    path('payment/webhook/', views.payment_webhook, name='payment_webhook'),
    path('payment/success/', views.payment_success, name='payment_success'),
    
    # Подписка
    path('subscription-required/', views.subscription_required, name='subscription_required'),
]