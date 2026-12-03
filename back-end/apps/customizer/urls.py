from django.urls import path
from . import views

app_name = 'customizer'

urlpatterns = [
    path('', views.customizer_page_view, name='jacket_customizer'),
    path('choose/', views.choose_order_type_view, name='choose_type'),
    path('api/pricing/calculate/', views.api_calculate_price, name='api_calculate_price'),
    path('api/colors/', views.api_colors, name='api_colors'),
    path('api/fonts/', views.api_fonts, name='api_fonts'),
    path('api/patches/', views.api_patches, name='api_patches'),
    path('api/upload/', views.api_upload_asset, name='api_upload'),
    path('api/drafts/', views.api_drafts, name='api_drafts'),
    path('api/drafts/<int:draft_id>/', views.api_draft_detail, name='api_draft_detail'),
]

