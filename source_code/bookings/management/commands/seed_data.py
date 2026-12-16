import random
from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from bookings.models import Booking, Contact, Resource


class Command(BaseCommand):
    help = "Create demo users, equipment and bookings. Safe to re-run: it tops up to the requested total."

    def add_arguments(self, parser):
        parser.add_argument("--bookings", type=int, default=300,
                            help="Total number of bookings wanted in the database")

    def handle(self, *args, **options):
        staff = User.objects.filter(username="staff").first()
        if staff is None:
            staff = User.objects.create_user("staff", "staff@example.com", "Staff12345!",
                                             is_staff=True, is_superuser=True)
        student = User.objects.filter(username="student").first()
        if student is None:
            student = User.objects.create_user("student", "student@example.com", "Student12345!")

        resources = list(Resource.objects.all())
        if not resources:
            items = [
                ("Oscilloscope A", "Electronics", "Lab 2", 3),
                ("Digital Multimeter", "Electronics", "Lab 2", 10),
                ("3D Printer", "Fabrication", "Workshop 1", 2),
                ("Soldering Station", "Electronics", "Lab 3", 6),
                ("Raspberry Pi Kit", "Computing", "Lab 1", 12),
                ("Projector", "AV", "Store Room", 4),
                ("Microscope", "Biology", "Lab 4", 5),
            ]
            resources = [
                Resource.objects.create(name=n, category=c, location=l, quantity=q,
                                        description=f"{n} available for supervised lab use.")
                for n, c, l, q in items
            ]

        missing = options["bookings"] - Booking.objects.count()
        if missing <= 0:
            self.stdout.write(self.style.WARNING("Enough bookings already exist. Nothing to add."))
            return

        statuses = list(Booking.Status.values)
        batch = []
        for i in range(missing):
            start_hour = random.randint(8, 16)
            batch.append(Booking(
                resource=random.choice(resources),
                user=random.choice([staff, student]),
                date=date.today() + timedelta(days=random.randint(-20, 60)),
                start_time=time(start_hour, 0),
                end_time=time(start_hour + 1, 0),
                purpose=random.choice(["Circuits lab", "Final project", "Practice session", "Demo prep"]),
                status=random.choice(statuses),
                contact=Contact(name=f"Demo User {i}", phone="3300 0000", email=f"demo{i}@example.com"),
            ))

        Booking.objects.bulk_create(batch, batch_size=500)
        self.stdout.write(self.style.SUCCESS(
            f"Ready: users staff/student, {len(resources)} resources, {missing} bookings added."))