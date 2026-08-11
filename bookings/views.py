from django.db import IntegrityError, transaction
from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BookingRequest, LSAProfile
from .serializers import (
    BookingCreateSerializer,
    BookingResponseSerializer,
    LSASearchSerializer,
)
from .services import PaymentGatewayError, create_payment_intent


class BookingCreateView(APIView):
    def post(self, request):
        serializer = BookingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            with transaction.atomic():
                # Lock the selected LSA row so concurrent requests cannot
                # both pass the availability check at the same time.
                lsa = LSAProfile.objects.select_for_update().get(pk=data["lsa"].pk)

                overlap_exists = BookingRequest.objects.filter(
                    lsa=lsa,
                    status__in=[
                        BookingRequest.Status.PENDING,
                        BookingRequest.Status.PAYMENT_PENDING,
                        BookingRequest.Status.CONFIRMED,
                    ],
                    start_time__lt=data["end_time"],
                    end_time__gt=data["start_time"],
                ).exists()

                if overlap_exists:
                    return Response(
                        {"detail": "LSA is already booked for this time window."},
                        status=status.HTTP_409_CONFLICT,
                    )

                booking = BookingRequest.objects.create(
                    parent=data["parent"],
                    lsa=lsa,
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    status=BookingRequest.Status.PAYMENT_PENDING,
                )

                try:
                    payment_id = create_payment_intent(booking)
                    booking.external_payment_id = payment_id
                    booking.status = BookingRequest.Status.CONFIRMED
                    booking.save(update_fields=["external_payment_id", "status", "updated_at"])
                except PaymentGatewayError:
                    booking.status = BookingRequest.Status.PAYMENT_FAILED
                    booking.save(update_fields=["status", "updated_at"])
                    return Response(
                        {"detail": "Payment could not be initiated.", "booking_id": booking.id},
                        status=status.HTTP_502_BAD_GATEWAY,
                    )

        except IntegrityError:
            return Response(
                {"detail": "Could not create booking."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            BookingResponseSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class LSASearchView(APIView):
    def get(self, request):
        skill = request.query_params.get("skill")
        start = request.query_params.get("start")
        end = request.query_params.get("end")

        qs = LSAProfile.objects.filter(is_active=True)

        if skill:
            # PostgreSQL JSONB containment: avoids loading every LSA in Python.
            qs = qs.filter(skills__contains=[skill])

        if start and end:
            qs = qs.exclude(
                bookings__status__in=[
                    BookingRequest.Status.PENDING,
                    BookingRequest.Status.PAYMENT_PENDING,
                    BookingRequest.Status.CONFIRMED,
                ],
                bookings__start_time__lt=end,
                bookings__end_time__gt=start,
            )

        # select_related is not needed because the result does not expose
        # related objects. The availability exclusion is expressed as SQL,
        # preventing an N+1 booking query per LSA.
        qs = qs.order_by("id").distinct()

        return Response(LSASearchSerializer(qs, many=True).data)
