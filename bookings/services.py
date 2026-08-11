import logging
import os
import requests

logger = logging.getLogger(__name__)


class PaymentGatewayError(Exception):
    pass


def create_payment_intent(booking):
    '''
    Mock external payment integration.

    The project uses a configurable URL so production code can point to a
    real provider while tests can mock requests.post without network access.
    '''
    url = os.getenv("PAYMENT_GATEWAY_URL", "https://example.com/mock-payment")
    payload = {
        "booking_id": booking.id,
        "amount": str(booking.lsa.hourly_rate),
        "currency": "INR",
    }

    try:
        response = requests.post(url, json=payload, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("payment_id", f"mock-{booking.id}")
    except (requests.RequestException, ValueError) as exc:
        logger.exception("Payment gateway failed for booking=%s", booking.id)
        raise PaymentGatewayError("Payment gateway unavailable") from exc
