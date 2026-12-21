from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('cart/', views.cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('api/orders/', views.create_order, name='create_order'),
    path('privacy/', views.privacy, name='privacy'),
]