from rest_framework import serializers
from .models import Room, Booking, Event, RoomImage

class RoomSerializer(serializers.ModelSerializer):
    # This maps 'base_price' from your model to 'price' in your JSON
    price = serializers.DecimalField(source='base_price', max_digits=10, decimal_places=2)
    
    class Meta:
        model = Room
        # Use 'price' here because we defined it above. 
        # Include 'main_image' so the homepage can display the photo.
        fields = ['slug', 'name', 'price', 'description', 'main_image']
    
class RoomImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomImage
        fields = ['id', 'image', 'caption']

class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ('ref_number', 'status', 'checkout_request_id')

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = '__all__'