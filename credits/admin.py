from django.contrib import admin
from .models import CreditTransaction, CreditRequest


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    """Credit Transaction Admin"""
    list_display = ['user', 'amount', 'transaction_type', 'balance_after', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['user__username', 'description']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Transaction', {'fields': ('amount', 'transaction_type', 'description', 'balance_after')}),
        ('Related Objects', {'fields': ('related_match', 'related_review'), 'classes': ('collapse',)}),
        ('Timestamp', {'fields': ('created_at',)}),
    )
    
    def has_add_permission(self, request):
        """Prevent manual creation - use CreditService instead"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion for audit trail"""
        return False


@admin.register(CreditRequest)
class CreditRequestAdmin(admin.ModelAdmin):
    """Credit Request Admin"""
    list_display = ['user', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'reason', 'admin_notes']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Request Info', {'fields': ('user', 'amount', 'reason', 'status')}),
        ('Admin Action', {'fields': ('admin_notes',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
    
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        # Implementation for bulk approval could be added here
        # For now, it just marks them as such
        queryset.update(status='approved')
    approve_requests.short_description = "Mark selected requests as Approved"

    def reject_requests(self, request, queryset):
        queryset.update(status='rejected')
    reject_requests.short_description = "Mark selected requests as Rejected"
