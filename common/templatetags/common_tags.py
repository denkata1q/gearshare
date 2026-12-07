from django import template
from django.utils.safestring import mark_safe

from loans.models import LoanRequest

register = template.Library()

@register.filter
def stars(value):
    try:
        rating=round(float(value))
    except (TypeError, ValueError):
        return ''
    rating=max(0,min(rating,5))
    full = '<i class="bi bi-star-fill"></i>' * rating
    empty = '<i class="bi bi-star"></i>' * (5 - rating)
    return mark_safe(f'<span class="text-warning" title="{rating} out of 5">{full}{empty}</span>')

@register.simple_tag
def pending_requests_count(user):
    if not user.is_authenticated:
        return 0
    return LoanRequest.objects.filter(item__owner=user,status='pending').count()