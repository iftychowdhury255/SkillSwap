from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages

from .models import Review
from .forms import ReviewForm
from exchange.models import Match
from credits.services import CreditService


class ReviewListView(ListView):
    """List of all reviews for a user"""
    model = Review
    template_name = 'reviews/review_list.html'
    context_object_name = 'reviews'
    
    def get_queryset(self):
        from auth_user.models import CustomUser
        username = self.kwargs.get('username')
        user = get_object_or_404(CustomUser, username=username)
        return Review.objects.filter(reviewee=user).order_by('-created_at')


class ReviewCreateView(LoginRequiredMixin, CreateView):
    """Create a new review for a completed match"""
    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review_create.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        match_id = self.kwargs.get('match_id')
        context['match'] = get_object_or_404(Match, id=match_id)
        return context
    
    def form_valid(self, form):
        match_id = self.kwargs.get('match_id')
        match = get_object_or_404(Match, id=match_id)
        
        # Determine who is being reviewed
        if self.request.user == match.offerer:
            reviewee = match.requester
        else:
            reviewee = match.offerer
            
        review = form.save(commit=False)
        review.match = match
        review.reviewer = self.request.user
        review.reviewee = reviewee
        
        try:
            review.save()
            # Reward reviewer with 1 credit
            CreditService.add_credits(
                user=self.request.user,
                amount=1,
                transaction_type='review_reward',
                description=f"Earned for reviewing match with {reviewee.username}",
                related_review=review
            )
            messages.success(self.request, "Review submitted! You earned 1 credit.")
            return redirect('dashboard')
        except Exception as e:
            messages.error(self.request, f"Error: {str(e)}")
            return self.form_invalid(form)
