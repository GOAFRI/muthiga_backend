from django.contrib import admin
from .models import Profile, Room, RoomImage, Booking, Event

# 1. Room Image Inline (Allows adding gallery photos inside the Room page)
class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 3  # Shows 3 empty slots by default

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'base_price', 'is_available')
    list_filter = ('is_available',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [RoomImageInline]

# 2. Booking Admin (Readable list of your customers)
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    # 'room' refers to the ForeignKey in your Booking model
    list_display = ('ref_number', 'guest_name', 'get_room_details','check_in','check_out','status')
    list_filter = ('room', 'status', 'check_in')
    search_fields = ('guest_name', 'ref_number', 'room__name', 'room__slug')

    # This function helps display the Room Name and Slug together in one column
    def get_room_details(self, obj):
        if obj.room:
            return f"{obj.room.slug}"
        return "No Room Assigned"
    
    get_room_details.short_description = 'Room (Name/Slug)'

# 3. Event Admin
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'time')
    list_filter = ('date',)
    search_fields = ('title', 'description')

# 4. Profile Admin (Security/Password Tracking)
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'last_password_change')
    search_fields = ('user__username', 'user__email')

# 5. RoomImage (Registering separately so you can manage orphaned photos if needed)
@admin.register(RoomImage)
class RoomImageAdmin(admin.ModelAdmin):
    list_display = ('room', 'caption')