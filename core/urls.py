from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('rooms/', views.RoomListView.as_view(), name='room_list'),
    path('rooms/<int:pk>/', views.RoomDetailView.as_view(), name='room_detail'),
    path('rooms/<int:pk>/book/', views.BookingCreateView.as_view(), name='booking_create'),
    path('booking/<int:pk>/confirm/', views.BookingConfirmView.as_view(), name='booking_confirm'),
    path('booking/success/<str:booking_id>/', views.booking_success, name='booking_success'),
    path('my-bookings/', views.MyBookingsView.as_view(), name='my_bookings'),
    path('booking/<int:pk>/cancel/', views.BookingCancelView.as_view(), name='booking_cancel'),
    path('booking/<int:pk>/review/', views.AddReviewView.as_view(), name='add_review'),
    path('contact/', views.ContactView.as_view(), name='contact'),
    path('dashboard/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
]
