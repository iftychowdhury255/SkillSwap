from django.contrib import admin
from .models import CreditTransaction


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
