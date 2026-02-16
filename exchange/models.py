from django.db import models
from django.conf import settings
from django.db.models import Q
from django.core.exceptions import ValidationError


MATCH_STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('accepted', 'Accepted'),
    ('rejected', 'Rejected'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]


class MatchManager(models.Manager):
    """Custom manager for Match model with intelligent matching logic"""
    
    def find_potential_matches(self, skill_request):
        """
        Find potential skill offers that match a given request.
        
        - Same skill
        - Different user (no self-matching)
        - Active offers only
        """
        return self.model.objects.none()  # Placeholder - actual logic in services.py
    
    def active(self):
        """Get active matches"""
        return self.filter(status='accepted')
    
    def for_user(self, user):
        """Get all matches involving a user"""
        return self.filter(Q(offer__user=user) | Q(request__user=user))


class Match(models.Model):
    """
    Match model representing a skill exchange between two users.
    
    When a SkillRequest is matched with a SkillOffer, a Match is created.
    This represents an agreement for skill exchange.
    """
    offer = models.ForeignKey(
        'skills.SkillOffer',
        on_delete=models.CASCADE,
        related_name='matches'
    )
    request = models.ForeignKey(
        'skills.SkillRequest',
        on_delete=models.CASCADE,
        related_name='matches'
    )
    status = models.CharField(
        max_length=20,
        choices=MATCH_STATUS_CHOICES,
        default='pending'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_matches',
        help_text='User who initiated the match'
    )
    notes = models.TextField(blank=True)
    matched_on = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = MatchManager()
    
    class Meta:
        ordering = ['-matched_on']
        verbose_name_plural = 'Matches'
        constraints = [
            models.UniqueConstraint(
                fields=['offer', 'request'],
                name='unique_offer_request_match'
            )
        ]
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['-matched_on']),
            models.Index(fields=['offer', 'request']),
        ]
    
    def clean(self):
        """
        Validation:
        - Offer and Request must be for the same skill
        - Cannot match own offers and requests
        """
        if hasattr(self, 'offer') and hasattr(self, 'request'):
            if self.offer.skill != self.request.skill:
                raise ValidationError("Offer and Request must be for the same skill.")
            
            if self.offer.user == self.request.user:
                raise ValidationError("Cannot match your own offer and request.")
    
    def __str__(self):
        return f"Match: {self.request.user.username} ↔ {self.offer.user.username} ({self.skill_name})"
    
    @property
    def skill_name(self):
        return self.offer.skill.name if self.offer else "N/A"
    
    @property
    def requester(self):
        """User who made the request"""
        return self.request.user
    
    @property
    def offerer(self):
        """User who made the offer"""
        return self.offer.user
    
    @property
    def is_active(self):
        """Check if match is accepted"""
        return self.status == 'accepted'
    
    @property
    def get_other_user(self):
        """
        Get the other user in this match (not the current user).
        This property version is used in templates.
        Returns the partner user based on who created the match.
        """
        # If created_by is the offerer, return the requester
        if self.created_by == self.offer.user:
            return self.request.user
        # If created_by is the requester, return the offerer
        elif self.created_by == self.request.user:
            return self.offer.user
        # Fallback: return requester if created_by is neither (shouldn't happen)
        return self.request.user
    
    def get_partner_user(self, current_user):
        """
        Get the other user in this match (not the current user).
        Method version for use in views where current_user is available.
        """
        if self.offer.user == current_user:
            return self.request.user
        elif self.request.user == current_user:
            return self.offer.user
        return None
