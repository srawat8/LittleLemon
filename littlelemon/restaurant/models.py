from django.conf import settings
from django.db import models


class MenuItem(models.Model):
    id = models.BigAutoField(primary_key=True, db_column='ID')
    title = models.CharField(max_length=255, db_column='Title')
    price = models.DecimalField(max_digits=10, decimal_places=2, db_column='Price')
    inventory = models.PositiveIntegerField(db_column='Inventory')

    class Meta:
        db_table = 'Menu'
        ordering = ['id']

    def __str__(self):
        return self.title


class Booking(models.Model):
    id = models.BigAutoField(primary_key=True, db_column='ID')
    name = models.CharField(max_length=255, db_column='Name')
    no_of_guests = models.PositiveIntegerField(db_column='No_of_guests')
    booking_date = models.DateTimeField(db_column='BookingDate')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='restaurant_bookings',
        db_column='user_id',
    )

    class Meta:
        db_table = 'Booking'
        ordering = ['booking_date']

    def __str__(self):
        return f'{self.name} - {self.booking_date:%Y-%m-%d %H:%M}'
