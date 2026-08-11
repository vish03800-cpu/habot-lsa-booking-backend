# Habot LSA Booking Backend

Production-oriented Django REST Framework prototype for the HabotConnect hiring project.

## Requirements

- Python 3.12+
- PostgreSQL 14+
- Git

## Setup

```bash
git clone <your-repository-url>
cd habot-booking-backend

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux

python manage.py migrate
python manage.py runserver
```

Set PostgreSQL credentials in `.env` or environment variables.

## Database design

Parent 1---N BookingRequest N---1 LSAProfile.

BookingRequest stores the requested time interval, status and external payment ID.

Indexes:
- LSA + start/end for booking availability checks.
- status for operational filtering.
- parent + created_at for parent booking history.
- active flag and email indexes.

## API

### POST /api/v1/bookings/

Example:

```json
{
  "parent": 1,
  "lsa": 1,
  "start_time": "2026-08-20T10:00:00Z",
  "end_time": "2026-08-20T11:00:00Z"
}
```

Returns `201` on success, `400` for validation errors, `409` for overlapping bookings and `502` when the payment gateway cannot be reached.

### GET /api/v1/lsas/search/

Examples:

`GET /api/v1/lsas/search/?skill=math`

`GET /api/v1/lsas/search/?skill=math&start=2026-08-20T10:00:00Z&end=2026-08-20T11:00:00Z`

The availability filter is executed in SQL instead of fetching every LSA and querying its bookings in a Python loop. This avoids the classic N+1 query pattern.

For PostgreSQL, the skills field uses JSONB containment through Django's JSONField.

### POST /api/v1/payments/webhook/

Example:

```json
{
  "payment_id": "pay-123",
  "event": "payment.succeeded"
}
```

Supported events:
- `payment.succeeded` -> `CONFIRMED`
- `payment.failed` -> `PAYMENT_FAILED`

## Double-booking protection

The booking transaction locks the selected LSA row with `select_for_update()`. While holding that lock, the service checks for an overlapping active booking:

`existing.start < requested.end AND existing.end > requested.start`

This makes concurrent booking attempts serialize on the same LSA.

For a high-scale production deployment, PostgreSQL exclusion constraints on a range column can provide an additional database-level guarantee.

## Mock payment integration

`bookings/services.py` calls a configurable external URL using `requests.post(..., timeout=5)`. Tests mock this boundary so the test suite does not depend on an external network.

## Tests

The suite covers:
1. Successful booking.
2. Invalid time window.
3. Overlapping booking.
4. Skill-based LSA search.
5. Excluding a booked LSA.
6. Unexpected payment failure propagation.

Run:

```bash
pytest -q
```

## GitHub Actions

`.github/workflows/tests.yml` starts PostgreSQL, installs dependencies, runs migrations and executes pytest on pushes and pull requests.

## Architecture choice

Django uses the MVT pattern internally, while Django REST Framework adds serializers and API views for REST endpoints. This keeps framework concerns separated from payment integration and booking business logic.

## Security / production notes

For a production deployment, add webhook signature verification, authentication/authorization, rate limiting, stricter ALLOWED_HOSTS/CORS/CSRF configuration, structured JSON logging, secrets management, and PostgreSQL range/exclusion constraints.

## Author

Full Name: Vishesh Gupta
Email: <your-email>
