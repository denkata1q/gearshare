from django.contrib import admin

from reviews.models import Review
# Register your models here.
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('loan','author','rating','created_at')
    list_filter = ('rating',)
    search_fields = ('author__username','loan__item__title')
    list_select_related = ('author','loan__item')
    readonly_fields = ('created_at','updated_at')
