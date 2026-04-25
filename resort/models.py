from django.db import models
from django.contrib.auth.models import User

from django.utils import timezone

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    last_password_change = models.DateTimeField(default=timezone.now)

    def is_password_expired(self):
        # Check if more than 30 days have passed
        return timezone.now() > self.last_password_change + timezone.timedelta(days=30)
    
# resort/models.py
# resort/models.py
class Room(models.Model):
    slug = models.SlugField(unique=True, primary_key=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    main_image = models.ImageField(upload_to='room_photos/')
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=800)
    extra_person_fee = models.DecimalField(max_digits=10, decimal_places=2, default=300)
    
    # ADD THIS FIELD
    is_available = models.BooleanField(default=True, help_text="Is this room currently open for booking?")

    def __str__(self):
        return self.name

class RoomImage(models.Model):
    """Allows for the +3 additional photos in your FE"""
    room = models.ForeignKey(Room, related_name='gallery', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='room_gallery/')
    caption = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"Photo for {self.room.name}"

class Booking(models.Model):
    checkout_request_id = models.CharField(max_length=100, blank=True, null=True, unique=True)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')
    ref_number = models.CharField(max_length=12, unique=True)
    guest_name = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15)
    check_in = models.DateField()
    check_out = models.DateField()
    guests_count = models.IntegerField(default=1)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, default='Pending')
    mpesa_receipt = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ref_number} - {self.guest_name}"

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    time = models.CharField(max_length=100, help_text="e.g. 7PM - Late")
    image = models.ImageField(upload_to='events/')

    def __str__(self):
        return self.title