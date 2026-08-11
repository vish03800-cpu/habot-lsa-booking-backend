from datetime import timedelta
from unittest.mock import patch

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from bookings.models import BookingRequest, LSAProfile, Parent


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def parent():
    return Parent.objects.create(name="Parent One", email="parent@example.com")


@pytest.fixture
def lsa():
    return LSAProfile.objects.create(
        name="LSA One",
        email="lsa@example.com",
        skills=["math", "reading"],
        hourly_rate=500,
    )


@pytest.fixture
def future_window():
    start = timezone.now() + timedelta(days=1)
    return start, start + timedelta(hours=1)


@pytest.mark.django_db
@patch("bookings.views.create_payment_intent", return_value="pay-123")
def test_create_booking_success(mock_payment, api_client, parent, lsa, future_window):
    start, end = future_window
    response = api_client.post("/api/v1/bookings/", {
        "parent": parent.id, "lsa": lsa.id,
        "start_time": start.isoformat(), "end_time": end.isoformat(),
    }, format="json")
    assert response.status_code == 201
    assert response.data["status"] == "CONFIRMED"
    mock_payment.assert_called_once()


@pytest.mark.django_db
@patch("bookings.views.create_payment_intent", return_value="pay-123")
def test_rejects_invalid_time(mock_payment, api_client, parent, lsa):
    start = timezone.now() + timedelta(days=1)
    end = start - timedelta(minutes=1)
    response = api_client.post("/api/v1/bookings/", {
        "parent": parent.id, "lsa": lsa.id,
        "start_time": start.isoformat(), "end_time": end.isoformat(),
    }, format="json")
    assert response.status_code == 400
    mock_payment.assert_not_called()


@pytest.mark.django_db
@patch("bookings.views.create_payment_intent", return_value="pay-123")
def test_rejects_overlapping_booking(mock_payment, api_client, parent, lsa, future_window):
    start, end = future_window
    BookingRequest.objects.create(
        parent=parent, lsa=lsa, start_time=start,
        end_time=end, status=BookingRequest.Status.CONFIRMED,
    )
    response = api_client.post("/api/v1/bookings/", {
        "parent": parent.id, "lsa": lsa.id,
        "start_time": (start + timedelta(minutes=15)).isoformat(),
        "end_time": (end + timedelta(minutes=15)).isoformat(),
    }, format="json")
    assert response.status_code == 409
    mock_payment.assert_not_called()


@pytest.mark.django_db
def test_lsa_search_filters_by_skill(api_client, lsa):
    response = api_client.get("/api/v1/lsas/search/?skill=math")
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == lsa.id


@pytest.mark.django_db
def test_lsa_search_excludes_booked_lsa(api_client, parent, lsa, future_window):
    start, end = future_window
    BookingRequest.objects.create(
        parent=parent, lsa=lsa, start_time=start,
        end_time=end, status=BookingRequest.Status.CONFIRMED,
    )
    response = api_client.get(
        f"/api/v1/lsas/search/?skill=math&start={start.isoformat()}&end={end.isoformat()}"
    )
    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
@patch("bookings.views.create_payment_intent", side_effect=Exception("unexpected"))
def test_unexpected_payment_error_is_not_silently_accepted(
    mock_payment, api_client, parent, lsa, future_window
):
    start, end = future_window
    with pytest.raises(Exception):
        api_client.post("/api/v1/bookings/", {
            "parent": parent.id, "lsa": lsa.id,
            "start_time": start.isoformat(), "end_time": end.isoformat(),
        }, format="json")
