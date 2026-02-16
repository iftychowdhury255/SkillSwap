from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Notification Admin"""
    list_display = ['user', 'notification_type', 'get_short_message', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'message']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    actions = ['mark_as_read', 'mark_as_unread']
    
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Notification', {'fields': ('notification_type', 'message', 'is_read')}),
        ('Related Objects', {
            'fields': ('related_match', 'related_message', 'related_review'),
            'classes': ('collapse',)
        }),
        ('Timestamp', {'fields': ('created_at',)}),
    )
    
    def get_short_message(self, obj):
        """Display shortened message"""
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    get_short_message.short_description = 'Message'
    
    def mark_as_read(self, request, queryset):
        """Mark selected notifications as read"""
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark selected as read"
    
    def mark_as_unread(self, request, queryset):
        """Mark selected notifications as unread"""
        queryset.update(is_read=False)
    mark_as_unread.short_description = "Mark selected as unread"
