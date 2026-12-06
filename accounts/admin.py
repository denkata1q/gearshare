
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import AppUser, Profile
# Register your models here.
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0

@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)
    inlines = (ProfileInline,)

    fieldsets = UserAdmin.fieldsets + (
        ('Contact', {'fields': ('phone_number',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Contact', {'fields': ('email', 'phone_number')}),
    )

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user','city','created_at')
    search_fields = ('user__username','city')
    list_select_related = ('user',)