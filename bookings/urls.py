from django.urls import path
from .views import BookingCreateView, LSASearchView
from .webhooks import payment_webhook

urlpatterns = [
    path("bookings/", BookingCreateView.as_view(), name="booking-create"),
    path("lsas/search/", LSASearchView.as_view(), name="lsa-search"),
    path("payments/webhook/", payment_webhook, name="payment-webhook"),
]
