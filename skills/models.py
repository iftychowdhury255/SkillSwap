from django.db import models
from django.conf import settings
from django.db.models import Q, F
from django.core.exceptions import ValidationError


# -----------------------------
# Shared Choices
# -----------------------------

LEVEL_CHOICES = [
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
    ('expert', 'Expert'),
]


MATCH_STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('accepted', 'Accepted'),
    ('rejected', 'Rejected'),
    ('completed', 'Completed'),
]


# -----------------------------
# Skill Model
# -----------------------------

class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return self.name


# -----------------------------
# Skill Offer
# -----------------------------

class SkillOffer(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='skill_offers'
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='offers'
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    experience_level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='intermediate'
    )

    available_times = models.CharField(
        max_length=200,
        blank=True
    )
    
    # Tags for categorization
    tags = models.ManyToManyField(
        'tags.Tag',
        related_name='skill_offers',
        blank=True,
        help_text='Tags for categorizing this offer'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'skill'],
                condition=Q(is_active=True),
                name='unique_active_offer_per_user_skill'
            )
        ]

        indexes = [
            models.Index(fields=['skill', 'is_active']),
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} offers {self.skill.name}"


# -----------------------------
# Skill Request
# -----------------------------

class SkillRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='skill_requests'
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='requests'
    )

    title = models.CharField(max_length=200)
    reason = models.TextField()

    desired_level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='beginner'
    )

    preferred_times = models.CharField(max_length=200, blank=True)
    
    # Tags for categorization
    tags = models.ManyToManyField(
        'tags.Tag',
        related_name='skill_requests',
        blank=True,
        help_text='Tags for categorizing this request'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'skill'],
                condition=Q(is_active=True),
                name='unique_active_request_per_user_skill'
            )
        ]

        indexes = [
            models.Index(fields=['skill', 'is_active']),
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} wants {self.skill.name}"


# -----------------------------
# Match Model - MOVED TO exchange app
# -----------------------------
# The Match model has been moved to the exchange app for better organization.
# See exchange/models.py for the Match model implementation.
