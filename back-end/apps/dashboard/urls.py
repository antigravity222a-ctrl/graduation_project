from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.overview_view, name='overview'),
    path('orders/', views.orders_list_view, name='orders_list'),
    path('orders/<int:order_number>/', views.order_detail_view, name='order_detail'),
    path('api/search/', views.api_global_search, name='api_search'),
    path('api/notifications/', views.api_notifications, name='api_notifications'),
]
