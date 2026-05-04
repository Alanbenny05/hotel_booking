from django import forms
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
from .models import Booking, Review, ContactMessage, Room, RoomCategory


class RoomSearchForm(forms.Form):
    """
    Form for searching and filtering rooms.
    """
    check_in = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': datetime.now().date().isoformat()
        }),
        required=False
    )
    check_out = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': datetime.now().date().isoformat()
        }),
        required=False
    )
    capacity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Number of guests'
        }),
        required=False
    )
    category = forms.ModelChoiceField(
        queryset=RoomCategory.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=False,
        empty_label='All Categories'
    )
    min_price = forms.DecimalField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min price',
            'step': '0.01'
        }),
        required=False
    )
    max_price = forms.DecimalField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max price',
            'step': '0.01'
        }),
        required=False
    )


class BookingForm(forms.ModelForm):
    """
    Form for creating and updating bookings.
    Includes validation for dates and availability.
    """
    class Meta:
        model = Booking
        fields = ['check_in', 'check_out', 'guests', 'special_requests']
        widgets = {
            'check_in': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': datetime.now().date().isoformat()
            }),
            'check_out': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': (datetime.now() + timedelta(days=1)).date().isoformat()
            }),
            'guests': forms.NumberInput(attrs={
                'class': 'form-control',
                'type': 'number',
                'min': '1',
                'id': 'guests-input'
            }),
            'special_requests': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Any special requests?'
            })
        }

    def __init__(self, *args, room=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.room = room

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')
        guests = cleaned_data.get('guests')

        # Validate check-in date is not in the past
        if check_in and check_in < datetime.now().date():
            raise ValidationError("Check-in date cannot be in the past.")

        # Validate check-out is after check-in
        if check_in and check_out and check_out <= check_in:
            raise ValidationError("Check-out date must be after check-in date.")

        # Validate guests don't exceed room capacity
        if guests and self.room and guests > self.room.capacity:
            raise ValidationError(
                f"Number of guests cannot exceed room capacity ({self.room.capacity})."
            )

        # Validate no date conflicts
        if check_in and check_out and self.room:
            if not self.room.is_available_for_dates(check_in, check_out):
                raise ValidationError(
                    "This room is not available for the selected dates. "
                    "Please choose different dates."
                )

        return cleaned_data


class ReviewForm(forms.ModelForm):
    """
    Form for adding reviews to completed bookings.
    """
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(
                choices=[(i, f'{i} Star{"s" if i != 1 else ""}') for i in range(1, 6)],
                attrs={'class': 'form-control'}
            ),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience...'
            })
        }


class ContactForm(forms.ModelForm):
    """
    Contact form for website visitors to reach the hotel.
    """
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Email'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Subject'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Your Message'
            })
        }
