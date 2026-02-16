from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.db import transaction
from django.db.models import Q

from .models import Match
from .forms import MatchCreationForm, MatchResponseForm
from .services import MatchingService
from skills.models import SkillOffer, SkillRequest


class UserMatchListView(LoginRequiredMixin, ListView):
    """List of all matches for the current user"""
    model = Match
    template_name = 'exchange/match_list.html'
    context_object_name = 'matches'
    
    def get_queryset(self):
        return Match.objects.filter(
            Q(offer__user=self.request.user) | Q(request__user=self.request.user)
        ).distinct().order_by('-matched_on')


class PotentialMatchListView(LoginRequiredMixin, ListView):
    """Automatically find potential matches for current user based on skills"""
    template_name = 'exchange/potential_matches.html'
    context_object_name = 'potential_matches'
    
    def get_queryset(self):
        try:
            return MatchingService.find_all_potential_matches_for_user(self.request.user)
        except Exception as e:
            print(f"Error finding potential matches: {str(e)}")
            return []
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add user's active requests for context
        context['user_requests'] = SkillRequest.objects.filter(
            user=self.request.user,
            is_active=True
        ).select_related('skill')
        return context


class MatchCreateView(LoginRequiredMixin, CreateView):
    """Create a new match between an offer and a request"""
    model = Match
    form_class = MatchCreationForm
    template_name = 'exchange/match_create.html'
    
    def form_valid(self, form):
        offer_id = self.kwargs.get('offer_id')
        request_id = self.kwargs.get('request_id')
        
        offer = get_object_or_404(SkillOffer, id=offer_id)
        request = get_object_or_404(SkillRequest, id=request_id)
        
        try:
            with transaction.atomic():
                match = MatchingService.create_match(
                    offer=offer,
                    request=request,
                    created_by=self.request.user,
                    notes=form.cleaned_data.get('notes', '')
                )
                messages.success(self.request, f"Match request sent successfully! 1 credit has been deducted.")
                return redirect('exchange:match_detail', pk=match.pk)
        except Exception as e:
            messages.error(self.request, f"Error creating match: {str(e)}")
            return self.form_invalid(form)


class MatchDetailView(LoginRequiredMixin, DetailView):
    """View details of a match and provide response options"""
    model = Match
    template_name = 'exchange/match_detail.html'
    context_object_name = 'match'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        match = self.get_object()
        
        # Add the other user to context for easy access in template
        context['other_user'] = match.get_partner_user(self.request.user)
        
        # Determine if user can respond to this match
        can_respond = False
        if match.status == 'pending' and self.request.user != match.created_by:
            can_respond = True
        elif match.status == 'accepted':
            can_respond = True
            
        if can_respond:
            context['form'] = MatchResponseForm(instance=match)
            
        return context
    
    def post(self, request, *args, **kwargs):
        match = self.get_object()
        form = MatchResponseForm(request.POST, instance=match)
        
        if form.is_valid():
            new_status = form.cleaned_data.get('status')
            
            try:
                if new_status == 'accepted':
                    MatchingService.accept_match(match, request.user)
                    messages.success(request, "Match accepted! You can now message each other.")
                elif new_status == 'rejected':
                    match.status = 'rejected'
                    match.save()
                    messages.info(request, "Match request declined.")
                elif new_status == 'completed':
                    MatchingService.complete_match(match, request.user)
                    messages.success(request, "Match marked as completed! Don't forget to leave a review to earn credits.")
                elif new_status == 'canceled':
                    match.status = 'canceled'
                    match.save()
                    messages.warning(request, "Match canceled.")
                
                return redirect('exchange:match_detail', pk=match.pk)
            except Exception as e:
                messages.error(request, f"Error: {str(e)}")
        
        return self.get(request, *args, **kwargs)
