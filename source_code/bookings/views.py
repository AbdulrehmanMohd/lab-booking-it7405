from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookingForm, ResourceForm, SignUpForm
from .models import Booking, Resource


def staff_required(view):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, "Only staff members can do that.")
            return redirect("home")
        return view(request, *args, **kwargs)

    wrapper.__name__ = view.__name__
    return wrapper


def home(request):
    context = {
        "resource_count": Resource.objects.count(),
        "pending_count": Booking.objects.filter(status=Booking.Status.PENDING).count(),
        "approved_count": Booking.objects.filter(status=Booking.Status.APPROVED).count(),
    }
    return render(request, "bookings/home.html", context)


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created. Welcome!")
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})


def resource_list(request):
    resources = Resource.objects.all()
    query = request.GET.get("q", "").strip()
    if query:
        resources = resources.filter(name__icontains=query)
    return render(request, "bookings/resource_list.html", {"resources": resources, "query": query})


@staff_required
def resource_create(request):
    form = ResourceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Equipment added successfully.")
        return redirect("resource_list")
    return render(request, "bookings/resource_form.html", {"form": form, "title": "Add equipment"})


@staff_required
def resource_update(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    form = ResourceForm(request.POST or None, instance=resource)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Equipment updated.")
        return redirect("resource_list")
    return render(request, "bookings/resource_form.html", {"form": form, "title": "Edit equipment"})


@staff_required
def resource_delete(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == "POST":
        resource.delete()
        messages.success(request, "Equipment deleted.")
        return redirect("resource_list")
    return render(request, "bookings/resource_confirm_delete.html", {"resource": resource})


@login_required
def booking_create(request, resource_id):
    resource = get_object_or_404(Resource, pk=resource_id)
    form = BookingForm(request.POST or None, resource=resource)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.resource = resource
        booking.user = request.user
        booking.save()
        messages.success(request, "Booking request submitted. It is now pending approval.")
        return redirect("booking_list")
    return render(request, "bookings/booking_form.html", {"form": form, "resource": resource})


@login_required
def booking_list(request):
    bookings = Booking.objects.select_related("resource", "user")
    if not request.user.is_staff:
        bookings = bookings.filter(user=request.user)
    status = request.GET.get("status", "")
    if status in Booking.Status.values:
        bookings = bookings.filter(status=status)
    page = Paginator(bookings, 10).get_page(request.GET.get("page"))
    return render(request, "bookings/booking_list.html",
                  {"page": page, "status": status, "statuses": Booking.Status.choices})


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if booking.user != request.user and not request.user.is_staff:
        messages.error(request, "You can only view your own bookings.")
        return redirect("booking_list")
    return render(request, "bookings/booking_detail.html", {"booking": booking})


def _change_status(request, pk, new_status, allowed_from, success_msg):
    booking = get_object_or_404(Booking, pk=pk)
    if booking.status not in allowed_from:
        messages.error(request, f"A {booking.status} booking cannot be changed this way.")
    else:
        booking.status = new_status
        booking.save()
        messages.success(request, success_msg)
    return redirect("booking_list")


@staff_required
@require_POST
def booking_approve(request, pk):
    return _change_status(request, pk, Booking.Status.APPROVED,
                          [Booking.Status.PENDING], "Booking approved.")


@staff_required
@require_POST
def booking_reject(request, pk):
    return _change_status(request, pk, Booking.Status.REJECTED,
                          [Booking.Status.PENDING], "Booking rejected.")


@login_required
@require_POST
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if booking.user != request.user and not request.user.is_staff:
        messages.error(request, "You can only cancel your own bookings.")
        return redirect("booking_list")
    return _change_status(request, pk, Booking.Status.CANCELLED,
                          [Booking.Status.PENDING, Booking.Status.APPROVED], "Booking cancelled.")
