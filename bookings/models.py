from django.db import models


class Parent(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return self.name


class LSAProfile(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    skills = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return self.name


class BookingRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAYMENT_PENDING = "PAYMENT_PENDING", "Payment pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        PAYMENT_FAILED = "PAYMENT_FAILED", "Payment failed"
        CANCELLED = "CANCELLED", "Cancelled"

    parent = models.ForeignKey(Parent, on_delete=models.CASCADE, related_name="bookings")
    lsa = models.ForeignKey(LSAProfile, on_delete=models.PROTECT, related_name="bookings")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    external_payment_id = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["lsa", "start_time", "end_time"]),
            models.Index(fields=["status"]),
            models.Index(fields=["parent", "created_at"]),
        ]

    def __str__(self):
        return f"Booking #{self.pk}"
