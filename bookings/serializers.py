from django.utils import timezone
from rest_framework import serializers
from .models import BookingRequest, LSAProfile


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingRequest
        fields = ["parent", "lsa", "start_time", "end_time"]

    def validate(self, attrs):
        if attrs["end_time"] <= attrs["start_time"]:
            raise serializers.ValidationError(
                {"end_time": "end_time must be later than start_time."}
            )
        if attrs["start_time"] < timezone.now():
            raise serializers.ValidationError(
                {"start_time": "Booking cannot start in the past."}
            )
        if not attrs["lsa"].is_active:
            raise serializers.ValidationError({"lsa": "LSA is not active."})
        return attrs


class BookingResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingRequest
        fields = [
            "id", "parent", "lsa", "start_time", "end_time",
            "status", "external_payment_id", "created_at"
        ]


class LSASearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = LSAProfile
        fields = ["id", "name", "email", "skills", "hourly_rate"]
