from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count

from skills.models import SkillOffer, SkillRequest, Skill
from exchange.models import Match


@login_required
def dashboard(request):
    user = request.user

    try:
        # -----------------------------------
        # Stats & Recent Activity
        # -----------------------------------
        user_offers = SkillOffer.objects.filter(user=user)
        user_requests = SkillRequest.objects.filter(user=user)
        user_matches = Match.objects.filter(
            Q(offer__user=user) | Q(request__user=user)
        ).select_related('offer__skill', 'offer__user', 'request__user')

        # Popular Skills for discovery
        popular_skills = (
            Skill.objects
            .annotate(
                total_activity=Count('offers', distinct=True) + Count('requests', distinct=True)
            )
            .filter(total_activity__gt=0)  # Only show skills with activity
            .order_by('-total_activity')[:6]
        )

        context = {
            # Statistics
            'total_offers': user_offers.count(),
            'active_offers': user_offers.filter(is_active=True).count(),
            'total_requests': user_requests.count(),
            'active_requests': user_requests.filter(is_active=True).count(),
            'total_matches': user_matches.count(),
            'pending_matches': user_matches.filter(status='pending').count(),
            'accepted_matches': user_matches.filter(status='accepted').count(),
            'completed_matches': user_matches.filter(status='completed').count(),
            
            # Recent Activity
            'recent_offers': user_offers.select_related('skill').order_by('-created_at')[:5],
            'recent_requests': user_requests.select_related('skill').order_by('-created_at')[:5],
            'recent_matches': user_matches.order_by('-matched_on')[:5],
            
            # Discovery
            'popular_skills': popular_skills,
        }

    except Exception as e:
        # Log the error (in production, use proper logging)
        print(f"Dashboard error: {str(e)}")
        
        # Provide minimal context to prevent page crash
        context = {
            'total_offers': 0,
            'active_offers': 0,
            'total_requests': 0,
            'active_requests': 0,
            'total_matches': 0,
            'pending_matches': 0,
            'accepted_matches': 0,
            'completed_matches': 0,
            'recent_offers': [],
            'recent_requests': [],
            'recent_matches': [],
            'popular_skills': [],
            'error_message': 'Unable to load some dashboard data. Please try again later.'
        }

    return render(request, 'dashboard/dashboard.html', context)

