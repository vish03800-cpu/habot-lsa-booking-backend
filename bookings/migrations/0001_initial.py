from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="LSAProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("skills", models.JSONField(default=list)),
                ("is_active", models.BooleanField(default=True)),
                ("hourly_rate", models.DecimalField(decimal_places=2, max_digits=10)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"indexes": [models.Index(fields=["is_active"], name="bookings_lsa_is_acti_5f0a67_idx")]},
        ),
        migrations.CreateModel(
            name="Parent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"indexes": [models.Index(fields=["email"], name="bookings_par_email_91f1aa_idx")]},
        ),
        migrations.CreateModel(
            name="BookingRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("start_time", models.DateTimeField()),
                ("end_time", models.DateTimeField()),
                ("status", models.CharField(choices=[("PENDING","Pending"),("PAYMENT_PENDING","Payment pending"),("CONFIRMED","Confirmed"),("PAYMENT_FAILED","Payment failed"),("CANCELLED","Cancelled")], default="PENDING", max_length=20)),
                ("external_payment_id", models.CharField(blank=True, max_length=120)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lsa", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="bookings", to="bookings.lsaprofile")),
                ("parent", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="bookings", to="bookings.parent")),
            ],
            options={"indexes": [
                models.Index(fields=["lsa","start_time","end_time"], name="bookings_boo_lsa_id_9b3c01_idx"),
                models.Index(fields=["status"], name="bookings_boo_status_5e1d6d_idx"),
                models.Index(fields=["parent","created_at"], name="bookings_boo_parent__8a9f7d_idx"),
            ]},
        ),
    ]
