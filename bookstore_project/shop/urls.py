from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalog, name='catalog'),
    path('add-to-cart/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('sus/<int:order_id>/', views.sus_view, name='sus'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('log-error/', views.log_error, name='log_error'),
    path('log-timing/', views.log_timing, name='log_timing'),
]