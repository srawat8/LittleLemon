from django.shortcuts import render
from django.utils import timezone
from rest_framework import generics, permissions, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.response import Response

from .models import Booking, MenuItem
from .permissions import StaffCanEditOrReadOnly
from .serializers import (
    BookingSerializer,
    MenuItemSerializer,
    RegistrationSerializer,
)


def home(request):
    return render(request, 'index.html', {'current_year': timezone.localdate().year})


def menu_page(request):
    return render(request, 'menu.html')


def booking_page(request):
    return render(request, 'booking.html')


class MenuItemListCreateView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [StaffCanEditOrReadOnly]


class MenuItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [StaffCanEditOrReadOnly]


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RegistrationView(generics.GenericAPIView):
    authentication_classes = []
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                'id': user.pk,
                'username': user.get_username(),
                'email': user.email,
                'token': token.key,
            },
            status=201,
        )


class TokenLoginView(ObtainAuthToken):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        token = Token.objects.get(key=response.data['token'])
        return Response(
            {
                'token': token.key,
                'id': token.user_id,
                'username': token.user.get_username(),
            }
        )
