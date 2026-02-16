from django.db import transaction
from django.core.exceptions import ValidationError
from skills.models import SkillOffer, SkillRequest
from .models import Match
from credits.services import CreditService
from notifications.services import NotificationService


class MatchingService:
    """
    Service layer for skill matching logic.
    
    Handles intelligent matching between offers and requests,
    including validation, credit deduction, and notifications.
    """
    
    @staticmethod
    def find_potential_matches(skill_request):
        """
        Find potential skill offers that match a given request.
        
        Args:
            skill_request: SkillRequest instance
        
        Returns:
            QuerySet of SkillOffer that match the request
        """
        return SkillOffer.objects.filter(
            skill=skill_request.skill,
            is_active=True
        ).exclude(
            user=skill_request.user  # Exclude self-matching
        )
    
    @staticmethod
    def find_potential_requests(skill_offer):
        """
        Find potential skill requests that match a given offer.
        
        Args:
            skill_offer: SkillOffer instance
        
        Returns:
            QuerySet of SkillRequest that match the offer
        """
        return SkillRequest.objects.filter(
            skill=skill_offer.skill,
            is_active=True
        ).exclude(
            user=skill_offer.user  # Exclude self-matching
        )
    
    @staticmethod
    def find_all_potential_matches_for_user(user):
        """
        Find all potential matches for a user based on their skill requests.
        
        This method looks at all active skill requests from the user and finds
        matching skill offers from other users.
        
        Args:
            user: CustomUser instance
        
        Returns:
            List of dictionaries containing match information:
            {
                'request': SkillRequest,
                'offers': QuerySet of matching SkillOffers,
                'skill': Skill
            }
        """
        # Get all active skill requests from the user
        user_requests = SkillRequest.objects.filter(
            user=user,
            is_active=True
        ).select_related('skill')
        
        potential_matches = []
        
        for skill_request in user_requests:
            # Find matching offers for each request
            matching_offers = SkillOffer.objects.filter(
                skill=skill_request.skill,
                is_active=True
            ).exclude(
                user=user  # Exclude self-matching
            ).select_related('user', 'skill')
            
            if matching_offers.exists():
                potential_matches.append({
                    'request': skill_request,
                    'offers': matching_offers,
                    'skill': skill_request.skill,
                    'count': matching_offers.count()
                })
        
        return potential_matches
    
    @staticmethod
    @transaction.atomic
    def create_match(offer, request, created_by, notes=''):
        """
        Create a match between an offer and a request.
        
        Validates the match, deducts credits, creates notification.
        
        Args:
            offer: SkillOffer instance
            request: SkillRequest instance
            created_by: User who is creating the match
            notes: Optional notes about the match
        
        Returns:
            Match instance
        
        Raises:
            ValidationError if validation fails
        """
        # Validate same skill
        if offer.skill != request.skill:
            raise ValidationError("Offer and Request must be for the same skill.")
        
        # Validate no self-matching
        if offer.user == request.user:
            raise ValidationError("Cannot match your own offer and request.")
        
        # Validate user is part of the match
        if created_by not in [offer.user, request.user]:
            raise ValidationError("Only users involved in the match can create it.")
        
        # Check if match already exists
        existing_match = Match.objects.filter(offer=offer, request=request).first()
        if existing_match:
            raise ValidationError("A match already exists between this offer and request.")
        
        # Check if user has sufficient credits
        MATCH_COST = 1
        if not CreditService.has_sufficient_credits(created_by, MATCH_COST):
            raise ValidationError(f"Insufficient credits. You need {MATCH_COST} credit(s) to create a match.")
        
        # Create the match
        match = Match.objects.create(
            offer=offer,
            request=request,
            created_by=created_by,
            notes=notes,
            status='pending'
        )
        
        # Deduct credits
        CreditService.deduct_credits(
            user=created_by,
            amount=MATCH_COST,
            transaction_type='match_cost',
            description=f"Created match for {match.skill_name}",
            related_match=match
        )
        
        # Send notifications to both parties
        NotificationService.notify_match_created(match, offer.user)
        NotificationService.notify_match_created(match, request.user)
        
        return match
    
    @staticmethod
    @transaction.atomic
    def accept_match(match, user):
        """
        Accept a pending match.
        
        Args:
            match: Match instance
            user: User accepting the match
        
        Returns:
            Updated Match instance
        
        Raises:
            ValidationError if validation fails
        """
        # Refresh from database to get the current actual status
        current_status = Match.objects.filter(pk=match.pk).values_list('status', flat=True).first()
        
        if current_status != 'pending':
            raise ValidationError("Only pending matches can be accepted.")
        
        # Only the user who didn't create the match can accept it
        if match.created_by == user:
            raise ValidationError("You cannot accept your own match request.")
        
        if user not in [match.offer.user, match.request.user]:
            raise ValidationError("Only users involved in the match can accept it.")
        
        match.status = 'accepted'
        match.save(update_fields=['status', 'updated_at'])
        
        # Notify the other party
        other_user = match.offerer if user == match.requester else match.requester
        NotificationService.notify_match_accepted(match, other_user)
        
        return match
    
    @staticmethod
    @transaction.atomic
    def complete_match(match, user):
        """
        Mark a match as completed.
        
        Args:
            match: Match instance
            user: User completing the match
        
        Returns:
            Updated Match instance
        """
        # Refresh from database to get the current actual status
        current_status = Match.objects.filter(pk=match.pk).values_list('status', flat=True).first()

        if current_status != 'accepted':
            raise ValidationError("Only accepted matches can be completed.")
        
        if user not in [match.offer.user, match.request.user]:
            raise ValidationError("Only users involved in the match can complete it.")
        
        match.status = 'completed'
        match.save(update_fields=['status', 'updated_at'])
        
        # Notify both parties
        NotificationService.notify_match_completed(match, match.offerer)
        NotificationService.notify_match_completed(match, match.requester)
        
        return match
