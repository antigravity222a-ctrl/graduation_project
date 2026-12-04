from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.overview_view, name='overview'),
    path('api/search/', views.api_global_search, name='api_search'),
    path('api/notifications/', views.api_notifications, name='api_notifications'),
]
