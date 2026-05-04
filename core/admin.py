from django.contrib import admin
from django.utils.html import format_html
from .models import RoomCategory, Room, Booking, Review, ContactMessage


@admin.register(RoomCategory)
class RoomCategoryAdmin(admin.ModelAdmin):
    """Admin for Room Categories."""
    list_display = ['name', 'created_at']
    search_fields = ['name']
    ordering = ['name']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    """Admin for Rooms with image preview."""
    list_display = ['room_number', 'category', 'floor', 'price_per_night', 
                    'capacity', 'is_available', 'is_active', 'image_preview']
    list_filter = ['category', 'is_available', 'is_active', 'floor']
    search_fields = ['room_number', 'description']
    readonly_fields = ['created_at', 'image_preview']
    fieldsets = (
        ('Basic Information', {
            'fields': ('room_number', 'category', 'floor', 'price_per_night')
        }),
        ('Details', {
            'fields': ('capacity', 'description', 'amenities', 'image', 'image_preview')
        }),
        ('Status', {
            'fields': ('is_available', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def image_preview(self, obj):
        """Display image preview in admin."""
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="100" style="border-radius: 5px;"/>',
                obj.image.url
            )
        return "No image"
    image_preview.short_description = "Image Preview"


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Admin for Bookings with status coloring."""
    list_display = ['booking_id', 'user', 'room', 'check_in', 'check_out', 
                    'status_colored', 'total_price', 'created_at']
    list_filter = ['status', 'created_at', 'check_in']
    search_fields = ['booking_id', 'user__username', 'room__room_number']
    readonly_fields = ['booking_id', 'total_price', 'created_at', 'updated_at']
    fieldsets = (
        ('Booking Information', {
            'fields': ('booking_id', 'user', 'room')
        }),
        ('Dates & Guests', {
            'fields': ('check_in', 'check_out', 'guests')
        }),
        ('Pricing & Status', {
            'fields': ('total_price', 'status')
        }),
        ('Special Requests', {
            'fields': ('special_requests',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['mark_confirmed', 'mark_completed', 'mark_cancelled']

    def status_colored(self, obj):
        """Display status with color coding."""
        colors = {
            'PENDING': '#FFC107',
            'CONFIRMED': '#28A745',
            'CANCELLED': '#DC3545',
            'COMPLETED': '#007BFF',
        }
        color = colors.get(obj.status, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_colored.short_description = "Status"

    def mark_confirmed(self, request, queryset):
        """Mark selected bookings as confirmed."""
        count = queryset.update(status='CONFIRMED')
        self.message_user(request, f"{count} booking(s) marked as CONFIRMED.")
    mark_confirmed.short_description = "Mark selected as CONFIRMED"

    def mark_completed(self, request, queryset):
        """Mark selected bookings as completed."""
        count = queryset.update(status='COMPLETED')
        self.message_user(request, f"{count} booking(s) marked as COMPLETED.")
    mark_completed.short_description = "Mark selected as COMPLETED"

    def mark_cancelled(self, request, queryset):
        """Mark selected bookings as cancelled."""
        count = queryset.update(status='CANCELLED')
        self.message_user(request, f"{count} booking(s) marked as CANCELLED.")
    mark_cancelled.short_description = "Mark selected as CANCELLED"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin for Reviews with star rating display."""
    list_display = ['user', 'room', 'rating_stars', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'room__room_number', 'comment']
    readonly_fields = ['booking', 'user', 'room', 'created_at', 'rating_stars']

    def rating_stars(self, obj):
        """Display rating as stars."""
        stars = '⭐' * obj.rating
        return format_html('<span style="font-size: 16px;">{}</span>', stars)
    rating_stars.short_description = "Rating"


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """Admin for Contact Messages."""
    list_display = ['name', 'email', 'subject', 'is_read', 'read_status_badge', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['name', 'email', 'subject', 'message', 'created_at']
    actions = ['mark_as_read', 'mark_as_unread']

    def read_status_badge(self, obj):
        """Display read status as badge."""
        if obj.is_read:
            return format_html(
                '<span style="background-color: #28A745; color: white; '
                'padding: 5px 10px; border-radius: 3px;">Read</span>'
            )
        return format_html(
            '<span style="background-color: #FFC107; color: black; '
            'padding: 5px 10px; border-radius: 3px;">Unread</span>'
        )
    read_status_badge.short_description = "Status"

    def mark_as_read(self, request, queryset):
        """Mark selected messages as read."""
        count = queryset.update(is_read=True)
        self.message_user(request, f"{count} message(s) marked as read.")
    mark_as_read.short_description = "Mark selected as READ"

    def mark_as_unread(self, request, queryset):
        """Mark selected messages as unread."""
        count = queryset.update(is_read=False)
        self.message_user(request, f"{count} message(s) marked as unread.")
    mark_as_unread.short_description = "Mark selected as UNREAD"
