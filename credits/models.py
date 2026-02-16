from django.db import models
from django.conf import settings


TRANSACTION_TYPE_CHOICES = [
    ('match_cost', 'Match Cost'),
    ('review_reward', 'Review Reward'),
    ('ai_usage', 'AI Usage'),
    ('admin_grant', 'Admin Grant'),
    ('signup_bonus', 'Signup Bonus'),
]


class CreditTransaction(models.Model):
    """
    Credit transaction log for tracking all credit movements.
    
    Every credit change is logged here for transparency and auditing.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='credit_transactions'
    )
    amount = models.IntegerField(help_text='Positive for credit, negative for debit')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    description = models.TextField(blank=True)
    balance_after = models.IntegerField(help_text='User balance after this transaction')
    
    # Optional related objects
    related_match = models.ForeignKey(
        'exchange.Match',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='credit_transactions'
    )
    related_review = models.ForeignKey(
        'reviews.Review',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='credit_transactions'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['transaction_type']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        sign = '+' if self.amount > 0 else ''
        return f"{self.user.username}: {sign}{self.amount} credits ({self.get_transaction_type_display()})"


class CreditRequest(models.Model):
    """
    Model to store and track credit increase requests from users.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='credit_requests'
    )
    amount = models.IntegerField(help_text='Number of credits requested')
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    admin_notes = models.TextField(blank=True, help_text='Notes from the admin about this request')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"Request for {self.amount} credits by {self.user.username} ({self.status})"
