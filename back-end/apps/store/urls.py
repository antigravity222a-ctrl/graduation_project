from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('shop/', views.shop_view, name='shop'),
    path('shop/<slug:slug>/', views.category_detail_view, name='category_detail'),
    path('product/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('product/<slug:slug>/review/', views.submit_review_view, name='submit_review'),
    path('gallery/', views.gallery_view, name='gallery'),
    path('policies/', views.policies_view, name='policies'),
    path('suggestions/submit/', views.submit_suggestion_view, name='submit_suggestion'),
]

