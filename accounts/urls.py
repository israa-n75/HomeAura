
from django.urls import path
from .views import (
    RegisterAPIView,
    AddressListCreateAPIView,
    AddressDetailAPIView,
)

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from rest_framework_simplejwt.views import TokenBlacklistView


urlpatterns = [
    # User Registration
    path('register/', RegisterAPIView.as_view(), name='register'),

    # JWT Login
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),

    # JWT Refresh
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # JWT Logout
    path('logout/', TokenBlacklistView.as_view(), name='token_blacklist'),

    # Address APIs
    path('addresses/', AddressListCreateAPIView.as_view(), name='address-list-create'),

    path('addresses/<int:pk>/', AddressDetailAPIView.as_view(), name='address-detail'),
]
