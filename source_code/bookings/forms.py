from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Booking, Contact, Resource


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ["name", "category", "location", "description", "quantity", "is_available"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.TextInput(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class BookingForm(forms.ModelForm):
    contact_name = forms.CharField(max_length=100, label="Contact name",
                                   widget=forms.TextInput(attrs={"class": "form-control"}))
    contact_phone = forms.CharField(max_length=30, label="Contact phone",
                                    widget=forms.TextInput(attrs={"class": "form-control"}))
    contact_email = forms.EmailField(label="Contact email",
                                     widget=forms.EmailInput(attrs={"class": "form-control"}))

    class Meta:
        model = Booking
        fields = ["date", "start_time", "end_time", "purpose"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "start_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "end_time": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "purpose": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, resource=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.resource = resource

    def clean(self):
        cleaned = super().clean()
        day = cleaned.get("date")
        start = cleaned.get("start_time")
        end = cleaned.get("end_time")

        if self.resource is not None and not self.resource.is_available:
            raise forms.ValidationError("This equipment is currently not available for booking.")
        if day and day < date.today():
            self.add_error("date", "You cannot book a date in the past.")
        if start and end and end <= start:
            self.add_error("end_time", "End time must be after the start time.")

        # overlap check
        if self.resource is not None and day and start and end and end > start:
            clashes = Booking.objects.filter(
                resource=self.resource,
                date=day,
                status__in=[Booking.Status.PENDING, Booking.Status.APPROVED],
            )
            for other in clashes:
                if start < other.end_time and end > other.start_time:
                    raise forms.ValidationError(
                        f"This item is already booked from {other.start_time:%H:%M} "
                        f"to {other.end_time:%H:%M} on that date. Please choose another slot."
                    )
        return cleaned

    def save(self, commit=True):
        booking = super().save(commit=False)
        booking.contact = Contact(
            name=self.cleaned_data["contact_name"],
            phone=self.cleaned_data["contact_phone"],
            email=self.cleaned_data["contact_email"],
        )
        if commit:
            booking.save()
        return booking


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
