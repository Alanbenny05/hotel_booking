from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, TemplateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
from datetime import datetime, timedelta
from decimal import Decimal
from .models import Room, RoomCategory, Booking, Review, ContactMessage
from .forms import BookingForm, ReviewForm, ContactForm, RoomSearchForm


class HomeView(TemplateView):
    """
    Homepage displaying featured rooms, stats, and testimonials.
    """
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.GET.get('logout') and not self.request.user.is_authenticated:
            messages.success(self.request, "You have been logged out successfully.")
        context['featured_rooms'] = Room.objects.filter(
            is_active=True,
            is_available=True
        ).order_by('?')[:3]
        context['total_rooms'] = Room.objects.filter(is_active=True).count()
        context['total_bookings'] = Booking.objects.filter(status='COMPLETED').count()
        return context


class RoomListView(ListView):
    """
    Display paginated list of rooms with filtering and search capabilities.
    """
    model = Room
    template_name = 'core/room_list.html'
    context_object_name = 'rooms'
    paginate_by = 6

    def get_queryset(self):
        queryset = Room.objects.filter(is_active=True)

        # Filter by category
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Filter by capacity
        capacity = self.request.GET.get('capacity')
        if capacity:
            try:
                queryset = queryset.filter(capacity__gte=int(capacity))
            except (ValueError, TypeError):
                pass

        # Filter by price range
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            try:
                queryset = queryset.filter(price_per_night__gte=Decimal(min_price))
            except (ValueError, TypeError):
                pass
        if max_price:
            try:
                queryset = queryset.filter(price_per_night__lte=Decimal(max_price))
            except (ValueError, TypeError):
                pass

        # Filter by date availability
        check_in = self.request.GET.get('check_in')
        check_out = self.request.GET.get('check_out')
        if check_in and check_out:
            try:
                check_in = datetime.strptime(check_in, '%Y-%m-%d').date()
                check_out = datetime.strptime(check_out, '%Y-%m-%d').date()

                # Exclude booked rooms
                booked_rooms = Booking.objects.filter(
                    status__in=['CONFIRMED', 'PENDING'],
                    check_out__gt=check_in,
                    check_in__lt=check_out
                ).values_list('room_id', flat=True)
                queryset = queryset.exclude(id__in=booked_rooms)
            except (ValueError, AttributeError):
                pass

        return queryset.order_by('room_number')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = RoomCategory.objects.all()
        context['search_form'] = RoomSearchForm(self.request.GET)
        return context


class RoomDetailView(DetailView):
    """
    Display detailed information about a specific room including reviews and amenities.
    """
    model = Room
    template_name = 'core/room_detail.html'
    context_object_name = 'room'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        room = self.get_object()
        context['reviews'] = Review.objects.filter(room=room)
        context['average_rating'] = room.get_average_rating()
        context['booking_form'] = BookingForm(room=room)
        return context


@method_decorator(login_required, name='dispatch')
class BookingCreateView(CreateView):
    """
    Create a new booking for a room. Requires user to be logged in.
    Validates availability and date constraints.
    """
    model = Booking
    form_class = BookingForm
    template_name = 'core/booking_form.html'

    def get_object(self):
        return get_object_or_404(Room, pk=self.kwargs['pk'])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        room = self.get_object()
        kwargs['room'] = room
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room'] = self.get_object()
        return context

    def form_valid(self, form):
        booking = form.save(commit=False)
        booking.user = self.request.user
        booking.room = self.get_object()
        booking.save()
        messages.success(self.request, "Booking created! Please confirm.")
        return redirect('core:booking_confirm', pk=booking.id)


@method_decorator(login_required, name='dispatch')
class BookingConfirmView(DetailView):
    """
    Confirmation page before finalizing a booking.
    """
    model = Booking
    template_name = 'core/booking_confirm.html'
    context_object_name = 'booking'

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)

    def post(self, request, *args, **kwargs):
        booking = self.get_object()
        booking.status = 'CONFIRMED'
        booking.save()
        messages.success(request, "Booking confirmed successfully!")
        return redirect('core:booking_success', booking_id=booking.booking_id)


@login_required
def booking_success(request, booking_id):
    """
    Display success message after booking confirmation.
    """
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    context = {'booking': booking}
    return render(request, 'core/booking_success.html', context)


@method_decorator(login_required, name='dispatch')
class MyBookingsView(LoginRequiredMixin, ListView):
    """
    Display all bookings for the logged-in user.
    """
    model = Booking
    template_name = 'core/my_bookings.html'
    context_object_name = 'bookings'
    paginate_by = 10

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related('review').order_by('-created_at')


@method_decorator(login_required, name='dispatch')
class BookingCancelView(View):
    """
    Cancel a booking (only PENDING or CONFIRMED status).
    """
    http_method_names = ['post']

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)

        if booking.status not in ['PENDING', 'CONFIRMED']:
            messages.error(request, "Only PENDING or CONFIRMED bookings can be cancelled.")
        else:
            booking.status = 'CANCELLED'
            booking.save()
            messages.success(request, "Booking cancelled successfully.")

        return redirect('core:my_bookings')


@method_decorator(login_required, name='dispatch')
class AddReviewView(CreateView):
    """
    Add a review for a completed booking.
    """
    model = Review
    form_class = ReviewForm
    template_name = 'core/add_review.html'

    def get_booking(self):
        return get_object_or_404(Booking, pk=self.kwargs['pk'], user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        booking = self.get_booking()
        context['booking'] = booking
        return context

    def form_valid(self, form):
        booking = self.get_booking()

        # Check if booking is completed and no review exists
        if booking.status != 'COMPLETED':
            messages.error(self.request, "You can only review completed bookings.")
            return redirect('core:my_bookings')

        if Review.objects.filter(booking=booking).exists():
            messages.error(self.request, "You already reviewed this booking.")
            return redirect('core:my_bookings')

        review = form.save(commit=False)
        review.booking = booking
        review.user = self.request.user
        review.room = booking.room
        review.save()
        messages.success(self.request, "Review added successfully!")
        return redirect('core:my_bookings')


class ContactView(CreateView):
    """
    Contact form view for website visitors.
    """
    model = ContactMessage
    form_class = ContactForm
    template_name = 'core/contact.html'
    success_url = '/'

    def form_valid(self, form):
        messages.success(self.request, "Thank you for contacting us. We'll get back to you soon!")
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class AdminDashboardView(UserPassesTestMixin, TemplateView):
    """
    Admin dashboard showing statistics and recent bookings.
    Only accessible to hotel staff.
    """
    template_name = 'core/dashboard.html'
    http_method_names = ['get', 'post']

    def post(self, request, *args, **kwargs):
        return self.get(request, *args, **kwargs)

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_hotel_staff

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Statistics
        context['total_bookings'] = Booking.objects.count()
        context['total_rooms'] = Room.objects.filter(is_active=True).count()
        context['available_rooms'] = Room.objects.filter(
            is_active=True,
            is_available=True
        ).count()
        context['pending_bookings'] = Booking.objects.filter(status='PENDING').count()

        # Revenue calculation
        completed_bookings = Booking.objects.filter(status='COMPLETED')
        context['total_revenue'] = sum(b.total_price for b in completed_bookings)

        # Recent bookings
        context['recent_bookings'] = Booking.objects.order_by('-created_at')[:10]

        # Booking status breakdown
        context['status_breakdown'] = Booking.objects.values('status').annotate(
            count=Count('id')
        )

        return context
