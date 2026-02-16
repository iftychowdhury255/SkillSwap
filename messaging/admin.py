from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Message Admin"""
    list_display = ['sender', 'receiver', 'get_short_content', 'is_read', 'sent_at']
    list_filter = ['is_read', 'sent_at']
    search_fields = ['sender__username', 'receiver__username', 'content']
    readonly_fields = ['sent_at']
    ordering = ['-sent_at']
    
    fieldsets = (
        ('Participants', {'fields': ('sender', 'receiver')}),
        ('Message', {'fields': ('content', 'is_read')}),
        ('Related', {'fields': ('related_match',), 'classes': ('collapse',)}),
        ('Timestamp', {'fields': ('sent_at',)}),
    )
    
    def get_short_content(self, obj):
        """Display shortened content"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    get_short_content.short_description = 'Content'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('sender', 'receiver')
