import json
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import BookingRequest


@csrf_exempt
def payment_webhook(request):
    if request.method != "POST":
        return JsonResponse({"detail": "POST required."}, status=405)

    try:
        payload = json.loads(request.body)
        payment_id = payload["payment_id"]
        event = payload["event"]
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"detail": "Invalid webhook payload."}, status=400)

    with transaction.atomic():
        booking = BookingRequest.objects.select_for_update().filter(
            external_payment_id=payment_id
        ).first()

        if not booking:
            return JsonResponse({"detail": "Booking not found."}, status=404)

        if event == "payment.succeeded":
            booking.status = BookingRequest.Status.CONFIRMED
        elif event == "payment.failed":
            booking.status = BookingRequest.Status.PAYMENT_FAILED
        else:
            return JsonResponse({"detail": "Unsupported event."}, status=400)

        booking.save(update_fields=["status", "updated_at"])

    return JsonResponse({"status": booking.status})
