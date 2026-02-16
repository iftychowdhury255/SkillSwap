from django.contrib import admin
from .models import Match


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    """Match Admin"""
    list_display = ['get_match_display', 'skill_name', 'status', 'created_by', 'matched_on']
    list_filter = ['status', 'matched_on']
    search_fields = ['offer__user__username', 'request__user__username', 'offer__skill__name']
    readonly_fields = ['matched_on', 'updated_at']
    ordering = ['-matched_on']
    
    fieldsets = (
        ('Match Details', {'fields': ('offer', 'request', 'status')}),
        ('Created By', {'fields': ('created_by', 'notes')}),
        ('Timestamps', {'fields': ('matched_on', 'updated_at')}),
    )
    
    def get_match_display(self, obj):
        """Display match participants"""
        return f"{obj.requester.username} ↔ {obj.offerer.username}"
    get_match_display.short_description = 'Match'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'offer__user', 'offer__skill',
            'request__user', 'request__skill',
            'created_by'
        )
