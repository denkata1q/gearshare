from django.contrib import admin
from loans.models import LoanRequest


# Register your models here.
@admin.register(LoanRequest)
class LoanRequestAdmin(admin.ModelAdmin):
    list_display = ('item', 'borrower', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status', 'start_date')
    search_fields = ('item__title', 'borrower__username')
    list_select_related = ('item', 'borrower')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'start_date'
    actions = ['mark_approved', 'mark_declined']

    @admin.action(description='Approve selected requests')
    def mark_approved(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='approved')
        self.message_user(request, f'{updated} request(s) approved.')

    @admin.action(description='Decline selected requests')
    def mark_declined(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='declined')
        self.message_user(request, f'{updated} request(s) declined.')

