from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.db import IntegrityError, transaction

from .models import Skill, SkillOffer, SkillRequest
from .forms import SkillOfferForm, SkillRequestForm


# =========================================
# Skill Views
# =========================================

def skill_list(request):
    skills = Skill.objects.annotate(
        offer_count=Count('offers', filter=Q(offers__is_active=True)),
        request_count=Count('requests', filter=Q(requests__is_active=True))
    )

    context = {
        "skills": skills,
        "total_skills": skills.count(),
    }
    return render(request, "skills/skill_list.html", context)


def browse_skills(request):
    query = request.GET.get("q", "").strip()
    skill_filter = request.GET.get("skill", "").strip()
    
    # Convert skill_filter to integer with validation
    selected_skill_id = None
    if skill_filter:
        try:
            selected_skill_id = int(skill_filter)
            # Validate skill exists
            if not Skill.objects.filter(id=selected_skill_id).exists():
                selected_skill_id = None
        except (ValueError, TypeError):
            # Invalid skill ID format, ignore it
            selected_skill_id = None

    offers = SkillOffer.objects.filter(is_active=True).select_related("user", "skill")
    skill_requests = SkillRequest.objects.filter(is_active=True).select_related("user", "skill")

    if query:
        offers = offers.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(skill__name__icontains=query)
        )

        skill_requests = skill_requests.filter(
            Q(title__icontains=query) |
            Q(reason__icontains=query) |
            Q(skill__name__icontains=query)
        )

    if selected_skill_id:
        offers = offers.filter(skill_id=selected_skill_id)
        skill_requests = skill_requests.filter(skill_id=selected_skill_id)

    context = {
        "offers": offers[:20],
        "skill_requests": skill_requests[:20],
        "skills": Skill.objects.all(),
        "query": query,
        "selected_skill_id": selected_skill_id,  # Pass as integer for proper comparison
    }
    return render(request, "skills/browse_skills.html", context)


# =========================================
# Offer Views
# =========================================

def offer_list(request):
    offers = (
        SkillOffer.objects
        .filter(is_active=True)
        .select_related("user", "skill")
        .order_by("-created_at")
    )
    return render(request, "skills/offer_list.html", {"offers": offers})


@login_required
def offer_create(request):
    form = SkillOfferForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        offer = form.save(commit=False)
        offer.user = request.user
        
        try:
            offer.save()
            messages.success(request, "Skill offer created successfully.")
            return redirect("skills:my_offers")
        except IntegrityError:
            # User already has an active offer for this skill
            skill_name = offer.skill.name
            messages.error(
                request, 
                f"You already have an active offer for '{skill_name}'. "
                f"Please edit your existing offer or deactivate it before creating a new one."
            )
            # Re-render the form with the error message
            return render(request, "skills/offer_form.html", {
                "form": form,
                "title": "Create Skill Offer"
            })

    return render(request, "skills/offer_form.html", {
        "form": form,
        "title": "Create Skill Offer"
    })


def offer_detail(request, pk):
    offer = get_object_or_404(
        SkillOffer.objects.select_related("user", "skill"),
        pk=pk
    )

    matching_requests = None
    if request.user.is_authenticated and request.user != offer.user:
        matching_requests = SkillRequest.objects.filter(
            skill=offer.skill,
            user=request.user,
            is_active=True
        )

    return render(request, "skills/offer_detail.html", {
        "offer": offer,
        "matching_requests": matching_requests
    })


@login_required
def offer_edit(request, pk):
    offer = get_object_or_404(SkillOffer, pk=pk, user=request.user)
    form = SkillOfferForm(request.POST or None, instance=offer)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Offer updated successfully.")
        return redirect("skills:offer_detail", pk=offer.pk)

    return render(request, "skills/offer_form.html", {
        "form": form,
        "title": "Edit Skill Offer",
        "offer": offer
    })


@login_required
def offer_delete(request, pk):
    offer = get_object_or_404(SkillOffer, pk=pk, user=request.user)

    if request.method == "POST":
        offer.delete()
        messages.success(request, "Offer deleted successfully.")
        return redirect("skills:my_offers")

    return render(request, "skills/offer_confirm_delete.html", {"offer": offer})


@login_required
def my_offers(request):
    offers = (
        SkillOffer.objects
        .filter(user=request.user)
        .select_related("skill")
        .order_by("-created_at")
    )
    return render(request, "skills/my_offers.html", {"offers": offers})


# =========================================
# Request Views
# =========================================

def request_list(request):
    skill_requests = (
        SkillRequest.objects
        .filter(is_active=True)
        .select_related("user", "skill")
        .order_by("-created_at")
    )
    return render(request, "skills/request_list.html", {"skill_requests": skill_requests})


@login_required
def request_create(request):
    form = SkillRequestForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        skill_request = form.save(commit=False)
        skill_request.user = request.user
        
        try:
            skill_request.save()
            messages.success(request, "Skill request created successfully.")
            return redirect("skills:my_requests")
        except IntegrityError:
            # User already has an active request for this skill
            skill_name = skill_request.skill.name
            messages.error(
                request, 
                f"You already have an active request for '{skill_name}'. "
                f"Please edit your existing request or deactivate it before creating a new one."
            )
            # Re-render the form with the error message
            return render(request, "skills/request_form.html", {
                "form": form,
                "title": "Create Skill Request"
            })

    return render(request, "skills/request_form.html", {
        "form": form,
        "title": "Create Skill Request"
    })


def request_detail(request, pk):
    skill_request = get_object_or_404(
        SkillRequest.objects.select_related("user", "skill"),
        pk=pk
    )

    matching_offers = None
    if request.user.is_authenticated and request.user != skill_request.user:
        matching_offers = SkillOffer.objects.filter(
            skill=skill_request.skill,
            user=request.user,
            is_active=True
        )

    return render(request, "skills/request_detail.html", {
        "skill_request": skill_request,
        "matching_offers": matching_offers
    })


@login_required
def request_edit(request, pk):
    skill_request = get_object_or_404(SkillRequest, pk=pk, user=request.user)
    form = SkillRequestForm(request.POST or None, instance=skill_request)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Request updated successfully.")
        return redirect("skills:request_detail", pk=skill_request.pk)

    return render(request, "skills/request_form.html", {
        "form": form,
        "title": "Edit Skill Request",
        "skill_request": skill_request
    })


@login_required
def request_delete(request, pk):
    skill_request = get_object_or_404(SkillRequest, pk=pk, user=request.user)

    if request.method == "POST":
        skill_request.delete()
        messages.success(request, "Request deleted successfully.")
        return redirect("skills:my_requests")

    return render(request, "skills/request_confirm_delete.html", {
        "skill_request": skill_request
    })


@login_required
def my_requests(request):
    skill_requests = (
        SkillRequest.objects
        .filter(user=request.user)
        .select_related("skill")
        .order_by("-created_at")
    )
    return render(request, "skills/my_requests.html", {"skill_requests": skill_requests})


# Match and MatchResponseForm have been moved to the exchange app.
