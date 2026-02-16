from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator


class CustomUser(AbstractUser):
    """
    Custom User Model with integrated profile fields and credits system.
    
    This model extends AbstractUser to include:
    - Profile information (bio, profile_image, location)
    - Credits for platform transactions
    - Skills taught and wanted to learn
    """
    # Contact & Identity
    email = models.EmailField(unique=True, verbose_name='Email Address')
    phone = models.CharField(max_length=15, blank=True, null=True)
    
    # Profile Information
    bio = models.TextField(max_length=500, blank=True, help_text='Tell us about yourself')
    profile_image = models.ImageField(
        upload_to='profile_images/', 
        default='default.jpg',
        blank=True,
        null=True
    )
    location = models.CharField(max_length=100, blank=True)
    
    # Credits System
    credits = models.IntegerField(
        default=10,
        validators=[MinValueValidator(0)],
        help_text='Platform credits for transactions'
    )
    
    # Skills - ManyToMany relationship with Skill model
    skills = models.ManyToManyField(
        'skills.Skill',
        related_name='users',
        blank=True,
        help_text='Skills you can teach'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'username'  
    REQUIRED_FIELDS = ['email'] 
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return self.username
    
    def has_sufficient_credits(self, amount=1):
        """Check if user has enough credits for an action"""
        return self.credits >= amount
    
    def get_full_name_or_username(self):
        """Return full name if available, otherwise username"""
        return self.get_full_name() or self.username
