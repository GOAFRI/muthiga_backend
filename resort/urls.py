# resort/urls.py
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from .views import (
    CheckPaymentStatusView, 
    CreateBookingView, 
    EventListView, 
    MpesaCallbackView, 
    RoomDetailView, 
    RoomListView
)

urlpatterns = [

    path('rooms/', RoomListView.as_view(), name='room-list'),
    path('bookings/create/', CreateBookingView.as_view(), name='create-booking'),
    path('mpesa/callback/', MpesaCallbackView.as_view(), name='mpesa-callback'),
    path('status/<str:ref>/', CheckPaymentStatusView.as_view(), name='check-status'),

    path('events/', EventListView.as_view(), name='event-list'),
    
    # --- Booking Logic ---
    path('bookings/', CreateBookingView.as_view(), name='booking-list-create'), # Map to base /bookings/
    
    path('bookings/status/<str:ref>/', CheckPaymentStatusView.as_view(), name='check-status'),
    
    # --- Room Detail ---
    path('rooms/<slug:slug>/', RoomDetailView.as_view(), name='room-detail'),
    
    # --- M-Pesa Callbacks ---
    # Using csrf_exempt is correct for Safaricom's POST requests
    path('payments/callback/', csrf_exempt(MpesaCallbackView.as_view()), name='mpesa-callback'),
    #path('mpesa/callback/', csrf_exempt(MpesaCallbackView.as_view()), name='mpesa_callback'),
]