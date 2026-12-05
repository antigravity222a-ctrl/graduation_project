from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('cart/', views.cart_view, name='cart'),
    path('cart/add-product/', views.add_product_to_cart_view, name='add_product_to_cart'),
    path('cart/add-custom-jacket/', views.add_custom_jacket_to_cart_view, name='add_custom_jacket_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_cart_item_view, name='remove_cart_item'),
    path('cart/apply-coupon/', views.apply_coupon_view, name='apply_coupon'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('<int:order_number>/payment-receipt/', views.payment_receipt_view, name='payment_receipt'),
    path('<int:order_number>/receipt-file/', views.order_receipt_file_view, name='order_receipt_file'),
    path('<int:order_number>/track/', views.order_detail_view, name='order_detail'),
    path('my-orders/', views.user_orders_list_view, name='my_orders'),
    path('user-orders/', views.user_orders_list_view, name='user_orders'),
]

