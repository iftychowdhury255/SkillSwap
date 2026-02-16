from django.shortcuts import render
from .models import HeroSection, Stat, Feature, Step, CTA


def home(request):
    context = {
        "hero": HeroSection.objects.first(),
        "stats": Stat.objects.all(),
        "features": Feature.objects.all(),
        "steps": Step.objects.all(),
        "cta": CTA.objects.first(),
    }
    return render(request, "pages/home.html", context)
