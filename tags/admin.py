from django.contrib import admin
from .models import Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Tag Admin"""
    list_display = ['name', 'slug', 'usage_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['slug', 'usage_count', 'created_at']
    ordering = ['-usage_count', 'name']
    
    fieldsets = (
        (None, {'fields': ('name', 'slug', 'description')}),
        ('Stats', {'fields': ('usage_count', 'created_at')}),
    )
