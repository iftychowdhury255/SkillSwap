from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    """
    Review model for skill exchanges.
    
    Users can leave reviews after completing a match,
    providing feedback and ratings for their experience.
    """
    match = models.ForeignKey(
        'exchange.Match',
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_given'
    )
    reviewee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews_received'
    )
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Rating from 1 to 5 stars'
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['match', 'reviewer'],
                name='unique_review_per_user_per_match'
            )
        ]
        indexes = [
            models.Index(fields=['reviewee', '-created_at']),
            models.Index(fields=['rating']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.reviewee.username} - {self.rating}⭐"
    
    @property
    def star_display(self):
        """Return stars as emoji string"""
        return "⭐" * self.rating


class ReviewManager(models.Manager):
    """Custom manager for Review model"""
    
    def get_average_rating(self, user):
        """Get average rating for a user"""
        from django.db.models import Avg
        result = self.filter(reviewee=user).aggregate(Avg('rating'))
        return result['rating__avg'] or 0
    
    def get_user_rating_summary(self, user):
        """Get rating summary for a user"""
        from django.db.models import Count
        return self.filter(reviewee=user).values('rating').annotate(count=Count('rating')).order_by('-rating')
