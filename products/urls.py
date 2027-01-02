
from django.urls import path

from .views import (
    CategoryListCreateAPIView,
    CategoryDetailAPIView,
    TagListCreateAPIView,
    TagDetailAPIView,
    ProductListCreateAPIView,
    ProductDetailAPIView
)


urlpatterns = [

    # Category URLs
    path(
        'categories/',
        CategoryListCreateAPIView.as_view(),
        name='category-list-create'
    ),
    path(
        'categories/<int:pk>/',
        CategoryDetailAPIView.as_view(),
        name='category-detail'
    ),

    # Tag URLs
    path(
        'tags/',
        TagListCreateAPIView.as_view(),
        name='tag-list-create'
    ),
    path(
        'tags/<int:pk>/',
        TagDetailAPIView.as_view(),
        name='tag-detail'
    ),

    # Product URLs
    path(
        'products/',
        ProductListCreateAPIView.as_view(),
        name='product-list-create'
    ),
    path(
        'products/<int:pk>/',
        ProductDetailAPIView.as_view(),
        name='product-detail'
    ),
]
