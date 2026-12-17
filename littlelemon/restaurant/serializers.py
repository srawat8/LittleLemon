from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from .models import Booking, MenuItem

User = get_user_model()


class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = ['id', 'title', 'price', 'inventory']

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError('Price cannot be negative.')
        return value


class BookingSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Booking
        fields = ['id', 'name', 'no_of_guests', 'booking_date', 'user']
        read_only_fields = ['id', 'user']

    def validate_no_of_guests(self, value):
        if value < 1:
            raise serializers.ValidationError('A booking must include at least one guest.')
        return value

    def validate_booking_date(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError('Booking date must be in the future.')
        return value


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    token = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'token']
        read_only_fields = ['id', 'token']

    def validate_password(self, value):
        validate_password(value, user=User(username=self.initial_data.get('username', '')))
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
