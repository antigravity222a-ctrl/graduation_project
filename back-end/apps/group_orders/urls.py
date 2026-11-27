from django.urls import path
from . import views

app_name = 'group_orders'

urlpatterns = [
    path('create/', views.create_group_view, name='create'),
    path('join/', views.join_group_view, name='join'),
    path('<int:group_id>/dashboard/', views.dashboard_view, name='dashboard'),
    path('slot/<int:slot_id>/customize/', views.slot_customize_view, name='slot_customize'),
    path('slot/<int:slot_id>/remove/', views.remove_slot_view, name='remove_slot'),
    path('<int:group_id>/toggle-lock/', views.toggle_lock_view, name='toggle_lock'),
    path('<int:group_id>/convert-to-cart/', views.convert_to_cart_view, name='convert_to_cart'),
]

