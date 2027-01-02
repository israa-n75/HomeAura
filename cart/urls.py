from django.urls import path
from .views import (
    CartAPIView,
    CartItemListCreateAPIView,
    CartItemDetailAPIView
)

urlpatterns = [
    path(
        '',
        CartAPIView.as_view(),
        name='cart-detail'
    ),

    path(
        'items/',
        CartItemListCreateAPIView.as_view(),
        name='cart-item-create'
    ),

    path(
        'items/<int:pk>/',
        CartItemDetailAPIView.as_view(),
        name='cart-item-detail'
    ),
]