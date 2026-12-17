from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    BookingViewSet,
    MenuItemDetailView,
    MenuItemListCreateView,
    RegistrationView,
    TokenLoginView,
)

router = DefaultRouter()
router.register('bookings', BookingViewSet, basename='booking')

urlpatterns = [
    path('menu-items/', MenuItemListCreateView.as_view(), name='menu-items'),
    path('menu-items/<int:pk>/', MenuItemDetailView.as_view(), name='menu-item-detail'),
    path('registration/', RegistrationView.as_view(), name='registration'),
    path('token-auth/', TokenLoginView.as_view(), name='token-auth'),
]

urlpatterns += router.urls
