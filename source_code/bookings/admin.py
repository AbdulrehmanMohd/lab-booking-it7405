from django.contrib import admin, messages

from .models import Booking, Resource


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "location", "quantity", "is_available")
    list_filter = ("category", "is_available")
    search_fields = ("name", "category", "location")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("resource", "user", "date", "start_time", "end_time", "status")
    list_filter = ("status", "date")
    search_fields = ("purpose",)
    actions = ["approve_selected"]

    @admin.action(description="Approve selected bookings")
    def approve_selected(self, request, queryset):
        updated = queryset.filter(status=Booking.Status.PENDING).update(status=Booking.Status.APPROVED)
        self.message_user(request, f"{updated} booking(s) approved.", messages.SUCCESS)
