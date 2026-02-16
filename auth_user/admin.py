from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser


class UserAdmin(BaseUserAdmin):
    """
    Custom User Admin with profile fields, credits, and skills.
    
    Professional admin interface with all features visible.
    """
    list_display = ['username', 'email', 'credits', 'get_skills_count', 'is_staff', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'location']
    ordering = ['-date_joined']
    readonly_fields = ['created_at', 'updated_at', 'date_joined', 'last_login']
    filter_horizontal = ['groups', 'user_permissions', 'skills']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        ('Profile', {'fields': ('bio', 'profile_image', 'location')}),
        ('Skills & Credits', {'fields': ('skills', 'credits')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'credits'),
        }),
    )
    
    def get_skills_count(self, obj):
        """Display count of skills user can teach"""
        return obj.skills.count()
    get_skills_count.short_description = 'Skills Count'


# Register custom User admin
admin.site.register(CustomUser, UserAdmin)