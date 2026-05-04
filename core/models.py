from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import datetime
import random
import string


class RoomCategory(models.Model):
    """
    Category of rooms (e.g., Standard, Deluxe, Suite, Presidential)
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Room Category'
        verbose_name_plural = 'Room Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Room(models.Model):
    """
    Hotel room model with all details and availability management.
    """
    room_number = models.CharField(max_length=20, unique=True)
    category = models.ForeignKey(RoomCategory, on_delete=models.PROTECT, related_name='rooms')
    floor = models.IntegerField(validators=[MinValueValidator(0)])
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    capacity = models.IntegerField(validators=[MinValueValidator(1)])
    description = models.TextField()
    amenities = models.TextField(help_text="Comma-separated list of amenities")
    image = models.ImageField(upload_to='rooms/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['room_number']

    def __str__(self):
        return f"Room {self.room_number} - {self.category.name}"

    def get_amenities_list(self):
        """Return amenities as a list"""
        return [a.strip() for a in self.amenities.split(',') if a.strip()]

    def is_available_for_dates(self, check_in, check_out):
        """
        Check if room is available for given dates.
        Returns True if available, False if already booked.
        """
        if not self.is_active or not self.is_available:
            return False

        # Check for conflicting bookings
        conflicts = Booking.objects.filter(
            room=self,
            status__in=['CONFIRMED', 'PENDING'],
            check_out__gt=check_in,
            check_in__lt=check_out
        )
        return not conflicts.exists()

    def get_average_rating(self):
        """Calculate average rating from reviews"""
        reviews = Review.objects.filter(room=self)
        if not reviews.exists():
            return 0
        return sum(r.rating for r in reviews) / reviews.count()


class Booking(models.Model):
    """
    Booking model to track room reservations.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    ]

    booking_id = models.CharField(max_length=20, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.IntegerField(validators=[MinValueValidator(1)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    special_requests = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.booking_id} - {self.room.room_number}"

    def get_duration_days(self):
        """Calculate number of nights"""
        delta = self.check_out - self.check_in
        return delta.days

    def calculate_total_price(self):
        """Calculate total price based on room price and duration"""
        days = self.get_duration_days()
        return self.room.price_per_night * days

    @property
    def has_review(self):
        """Return True if the booking already has an associated review."""
        return hasattr(self, 'review')

    def save(self, *args, **kwargs):
        """Override save to auto-generate booking_id and set total_price"""
        if not self.booking_id:
            # Generate unique booking ID
            year = datetime.now().year
            random_suffix = ''.join(random.choices(string.digits, k=5))
            self.booking_id = f"BK-{year}-{random_suffix}"

        # Calculate total price before saving
        self.total_price = self.calculate_total_price()

        super().save(*args, **kwargs)


class Review(models.Model):
    """
    Guest reviews for completed bookings.
    """
    RATING_CHOICES = [(i, i) for i in range(1, 6)]

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=RATING_CHOICES, validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.user.username} for {self.room.room_number}"


class ContactMessage(models.Model):
    """
    Contact form submissions from website visitors.
    """
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Contact Message'
        verbose_name_plural = 'Contact Messages'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} - {self.name}"
