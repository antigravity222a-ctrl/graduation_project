from django.urls import path
from . import views, views_phase_d, views_phase_e, views_phase_g

app_name = 'dashboard'

urlpatterns = [
    path('', views.overview_view, name='overview'),
    path('orders/', views.orders_list_view, name='orders_list'),
    path('orders/<int:order_number>/', views.order_detail_view, name='order_detail'),
    path('group-orders/', views_phase_d.group_orders_list_view, name='group_orders_list'),
    path('group-orders/<int:group_id>/', views_phase_d.group_order_detail_view, name='group_order_detail'),
    path('catalog/', views_phase_d.catalog_view, name='catalog'),
    path('catalog/product/<int:product_id>/images/', views_phase_g.product_images_view, name='product_images'),
    path('customizer/', views_phase_d.customizer_manage_view, name='customizer_manage'),
    path('cms/', views_phase_g.cms_view, name='cms'),
    path('promotions/', views_phase_g.promotions_view, name='promotions'),
    path('reports/', views_phase_g.reports_view, name='reports'),
    path('activity/', views_phase_e.activity_view, name='activity'),
    path('users/', views_phase_e.users_list_view, name='users_list'),
    path('settings/', views_phase_e.settings_view, name='settings'),
    path('api/search/', views.api_global_search, name='api_search'),
    path('api/notifications/', views.api_notifications, name='api_notifications'),
]
