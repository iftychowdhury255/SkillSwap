from django.contrib import admin
from .models import HeroSection, Stat, Feature, Step, CTA


@admin.register(HeroSection)
class HeroSectionAdmin(admin.ModelAdmin):
    list_display = ["id"]


@admin.register(Stat)
class StatAdmin(admin.ModelAdmin):
    list_display = ["label", "number"]
    search_fields = ["label"]


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ["title"]
    search_fields = ["title"]


@admin.register(Step)
class StepAdmin(admin.ModelAdmin):
    list_display = ["title", "order"]
    ordering = ["order"]


@admin.register(CTA)
class CTAAdmin(admin.ModelAdmin):
    list_display = ["id"]
