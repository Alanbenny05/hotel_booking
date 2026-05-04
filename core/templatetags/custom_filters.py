from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def star_rating(value):
    """Render star icons for a numeric rating."""
    try:
        rating = int(float(value))
    except (TypeError, ValueError):
        return ''
    stars = ' '.join(['<i class="fas fa-star text-warning"></i>' for _ in range(max(0, min(rating, 5)))])
    return mark_safe(stars)

@register.filter
def as_int(value):
    """Convert a float or string to integer for iteration."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0
