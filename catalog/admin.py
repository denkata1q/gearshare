from django.contrib import admin
from catalog.models import Category, Tag, Item
# Register your models here.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name','slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'category', 'condition', 'deposit', 'is_available', 'created_at')
    list_filter = ('category', 'condition', 'is_available', 'tags')
    search_fields = ('title', 'description', 'owner__username')
    list_editable = ('is_available',)
    filter_horizontal = ('tags', 'favourite_by')
    list_select_related = ('owner', 'category')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'