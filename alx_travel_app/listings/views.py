# listings/views.py

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Booking, Listing, Review
from .serializers import BookingSerializer, ListingSerializer, ReviewSerializer

# Chapa integration imports
import os
import requests
from rest_framework.views import APIView
from .models import Payment
from rest_framework import status
from django.conf import settings
from .serializers import BookingSerializer, ListingSerializer, ReviewSerializer

# Helper to get Chapa secret key from environment
def get_chapa_secret_key():
    return os.environ.get('CHAPA_SECRET_KEY', getattr(settings, 'CHAPA_SECRET_KEY', None))

# Payment Initiation API
class ChapaInitiatePayment(APIView):
    def post(self, request):
        data = request.data
        amount = data.get('amount')
        booking_reference = data.get('booking_reference')
        email = data.get('email')
        currency = data.get('currency', 'ETB')
        first_name = data.get('first_name', 'User')
        last_name = data.get('last_name', 'User')

        chapa_url = 'https://api.chapa.co/v1/transaction/initialize'
        headers = {
            'Authorization': f'Bearer {get_chapa_secret_key()}',
            'Content-Type': 'application/json',
        }
        payload = {
            'amount': amount,
            'currency': currency,
            'email': email,
            'first_name': first_name,
            'last_name': last_name,
            'tx_ref': booking_reference,
            'callback_url': data.get('callback_url', ''),
            'return_url': data.get('return_url', ''),
        }
        try:
            response = requests.post(chapa_url, json=payload, headers=headers)
            resp_json = response.json()
            if resp_json.get('status') == 'success':
                checkout_url = resp_json['data']['checkout_url']
                transaction_id = resp_json['data']['tx_ref']
                payment = Payment.objects.create(
                    booking_reference=booking_reference,
                    amount=amount,
                    transaction_id=transaction_id,
                    status='Pending',
                )
                return Response({'checkout_url': checkout_url, 'transaction_id': transaction_id}, status=status.HTTP_200_OK)
            else:
                return Response({'error': resp_json.get('message', 'Failed to initiate payment')}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Payment Verification API
class ChapaVerifyPayment(APIView):
    def post(self, request):
        transaction_id = request.data.get('transaction_id')
        booking_reference = request.data.get('booking_reference')
        chapa_url = f'https://api.chapa.co/v1/transaction/verify/{transaction_id}'
        headers = {
            'Authorization': f'Bearer {get_chapa_secret_key()}',
        }
        try:
            response = requests.get(chapa_url, headers=headers)
            resp_json = response.json()
            payment = Payment.objects.filter(booking_reference=booking_reference, transaction_id=transaction_id).first()
            if not payment:
                return Response({'error': 'Payment record not found.'}, status=status.HTTP_404_NOT_FOUND)
            if resp_json.get('status') == 'success' and resp_json['data']['status'] == 'success':
                payment.status = 'Completed'
                payment.save()
                # TODO: Trigger Celery email task here
                return Response({'message': 'Payment completed successfully.'}, status=status.HTTP_200_OK)
            else:
                payment.status = 'Failed'
                payment.save()
                return Response({'error': 'Payment verification failed.'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ListingViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows listings to be viewed or edited.
    """

    queryset = Listing.objects.all().order_by("-created_at")
    serializer_class = ListingSerializer
    lookup_field = "id"

    def get_queryset(self):
        """
        Optionally filter listings by various parameters.
        """
        queryset = super().get_queryset()
        # Example of filtering by query parameters
        max_price = self.request.query_params.get("max_price")
        if max_price is not None:
            queryset = queryset.filter(price_per_night__lte=max_price)
        return queryset

    @action(detail=True, methods=["get"])
    def reviews(self, request, id=None):
        """
        Retrieve all reviews for a specific listing.
        """
        listing = self.get_object()
        reviews = Review.objects.filter(listing=listing)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class BookingViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows bookings to be viewed or edited.
    """

    serializer_class = BookingSerializer
    lookup_field = "id"

    def get_queryset(self):
        """
        Optionally filter bookings by listing_id or user.
        """
        queryset = Booking.objects.all().order_by("-created_at")
        listing_id = self.request.GET.get("listing_id")
        user_id = self.request.GET.get("user_id")

        if listing_id:
            queryset = queryset.filter(listing_id=listing_id)
        if user_id:
            queryset = queryset.filter(user_id=user_id)

        return queryset

    def perform_create(self, serializer):
        """
        Automatically set the user to the current user when creating a booking.
        """
        serializer.save(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        """
        Override destroy to prevent deletion of confirmed bookings.
        """
        instance = self.get_object()
        if instance.status == "confirmed":
            return Response(
                {"detail": "Cannot delete a confirmed booking."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        """
        Handle PATCH requests for updating a booking.
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        # Save the updated instance
        self.perform_update(serializer)

        # Refresh the instance from the database to get the updated status
        instance.refresh_from_db()

        return Response(serializer.data)
