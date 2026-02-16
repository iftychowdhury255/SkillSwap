from django.contrib import admin
from .models import Skill, SkillOffer, SkillRequest


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at', 'total_offers', 'total_requests']
    search_fields = ['name', 'description']
    list_per_page = 20
    
    def total_offers(self, obj):
        return obj.offers.count()
    total_offers.short_description = 'Offers'
    
    def total_requests(self, obj):
        return obj.requests.count()
    total_requests.short_description = 'Requests'


@admin.register(SkillOffer)
class SkillOfferAdmin(admin.ModelAdmin):
    list_display = ['user', 'skill', 'title', 'experience_level', 'is_active', 'created_at']
    list_filter = ['is_active', 'experience_level', 'created_at', 'skill']
    search_fields = ['user__username', 'skill__name', 'title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['tags']
    list_per_page = 20
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('user', 'skill', 'title', 'description')
        }),
        ('Details', {
            'fields': ('experience_level', 'available_times', 'tags', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SkillRequest)
class SkillRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'skill', 'title', 'desired_level', 'is_active', 'created_at']
    list_filter = ['is_active', 'desired_level', 'created_at', 'skill']
    search_fields = ['user__username', 'skill__name', 'title', 'reason']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['tags']
    list_per_page = 20
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('user', 'skill', 'title', 'reason')
        }),
        ('Details', {
            'fields': ('desired_level', 'preferred_times', 'tags', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Note: Match model has been moved to the exchange app.
# See exchange/admin.py for MatchAdmin configuration.