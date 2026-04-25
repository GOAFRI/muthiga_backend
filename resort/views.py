import json

from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
import uuid
from rest_framework.permissions import AllowAny
from .mpesa import MpesaClient
from .models import Booking, Room, Event
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.http import HttpResponse
from .utils import render_to_pdf
from rest_framework import viewsets
from .serializers import RoomSerializer, BookingSerializer, EventSerializer
from rest_framework import generics

    
class RoomDetailView(APIView):
    def get(self, request, slug):
        room = get_object_or_404(Room, slug=slug)
        gallery = [request.build_absolute_uri(img.image.url) for img in room.gallery.all()]
        
        return Response({
            "slug": room.slug,
            "name": room.name,
            "base_price": float(room.base_price),
            "description": room.description,
            "main_image": request.build_absolute_uri(room.main_image.url) if room.main_image else None,
            "gallery": gallery,
            "extra_fee": float(room.extra_person_fee)
        })

    
class EventListView(APIView):
    def get(self, request):
        events = Event.objects.all().order_by('date')
        data = [{
            "title": event.title,
            "description": event.description,
            "date": event.date.strftime("%d %b %Y"),
            "time": event.time,
            "image": request.build_absolute_uri(event.image.url) if event.image else None,
        } for event in events]
        return Response(data)

def send_confirmation_email(booking):
    subject = f"Booking Confirmed: {booking.ref_number}"
    html_message = render_to_string('emails/confirmation.html', {'booking': booking})
    
    send_mail(
        subject,
        "Your booking is confirmed!", # Fallback plain text
        'bookings@muthigaresort.co.ke',
        [booking.email], # Ensure you collect email in the booking form!
        html_message=html_message,
        fail_silently=False,
    )

def generate_ticket(request, booking_id):
    booking = Booking.objects.get(id=booking_id)
    data = {
        'booking': booking,
        'resort_name': 'Muthiga Resort',
    }
    pdf = render_to_pdf('emails/ticket_template.html', data)
    
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        filename = f"Ticket_{booking.reference_number}.pdf"
        content = f"attachment; filename={filename}"
        response['Content-Disposition'] = content
        return response
    return HttpResponse("Error generating PDF", status=400)  


#clean
# 1. Create Booking & Trigger M-Pesa
class CreateBookingView(APIView):
    def post(self, request):
        data = request.data
        try:
            room = get_object_or_404(Room, slug=data.get('room_slug'))
            raw_phone = data.get('phone') or data.get('phone_number')
            guests = int(data.get('guests', 1))
            
            # Pricing logic based on your model fields
            base_price = float(room.base_price)
            extra_fee = float(room.extra_person_fee)
            total_amount = base_price + ((guests - 1) * extra_fee) if guests > 1 else base_price

            booking_ref = f"MGR-{uuid.uuid4().hex[:4].upper()}"

            booking = Booking.objects.create(
                room=room,
                guest_name=data.get('name', 'Guest'),
                phone_number=raw_phone,
                guests_count=guests,
                check_in=data.get('check_in'),
                check_out=data.get('check_out'),
                total_amount=total_amount,
                ref_number=booking_ref,
                status='Pending'
            )

            mpesa = MpesaClient()
            payment_response = mpesa.stk_push(raw_phone, total_amount, booking_ref)
            
            if payment_response.get('ResponseCode') == '0':
                booking.checkout_request_id = payment_response.get('CheckoutRequestID')
                booking.save()
                return Response({
                    "status": "pending",
                    "checkout_id": booking.checkout_request_id,
                    "ref_number": booking_ref
                }, status=201)
            
            return Response({"error": payment_response.get('CustomerMessage', 'Safaricom Error')}, status=400)

        except Exception as e:
            return Response({"error": str(e)}, status=500)

# 2. M-Pesa Callback (For automated confirmation)
@method_decorator(csrf_exempt, name='dispatch')
class MpesaCallbackView(APIView):
    authentication_classes = [] 
    permission_classes = [AllowAny]
    def post(self, request, *args, **kwargs):      
        stk_data = request.data
        callback_body = stk_data.get('Body', {}).get('stkCallback', {})
        checkout_id = callback_body.get('CheckoutRequestID')
        result_code = callback_body.get('ResultCode')

        if result_code == 0:
            try:
                booking = Booking.objects.get(checkout_request_id=checkout_id)
                metadata = callback_body.get('CallbackMetadata', {}).get('Item', [])
                receipt = next((i.get('Value') for i in metadata if i.get('Name') == 'MpesaReceiptNumber'), None)

                booking.status = 'Confirmed'
                booking.mpesa_receipt = receipt
                booking.save()
            except Booking.DoesNotExist:
                pass
        return Response({"ResultCode": 0, "ResultDesc": "Accepted"})

# 3. Simple List Views
class RoomListView(APIView):
    def get(self, request):
        rooms = Room.objects.all()
        # The serializer handles the slug, name, price, and main_image automatically
        serializer = RoomSerializer(rooms, many=True)
        return Response(serializer.data)

class CheckPaymentStatusView(APIView):
    def get(self, request, ref):
        booking = get_object_or_404(Booking, ref_number=ref)
        return Response({
            "status": booking.status,
            "ref": booking.ref_number,
            "guest_name": booking.guest_name,
            "phone_number": booking.phone_number,
            "room_name": booking.room.name,
            "check_in": booking.check_in,
            "check_out": booking.check_out,
            "total_amount": booking.total_amount,
            "mpesa_receipt": booking.mpesa_receipt
        })