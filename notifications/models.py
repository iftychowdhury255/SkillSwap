from django.db import models
from django.conf import settings


NOTIFICATION_TYPE_CHOICES = [
    ('match_created', 'Match Created'),
    ('message_received', 'Message Received'),
    ('review_received', 'Review Received'),
    ('match_accepted', 'Match Accepted'),
    ('match_completed', 'Match Completed'),
    ('credit_earned', 'Credit Earned'),
    ('system', 'System Notification'),
]


class NotificationManager(models.Manager):
    """Custom manager for notifications"""
    
    def unread(self):
        """Get unread notifications"""
        return self.filter(is_read=False)
    
    def for_user(self, user):
        """Get notifications for a specific user"""
        return self.filter(user=user)


class Notification(models.Model):
    """
    Notification model for user alerts.
    
    Tracks all user notifications with support for different types
    and related objects.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    
    # Optional related objects for linking notifications to their source
    related_match = models.ForeignKey(
        'exchange.Match',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    related_message = models.ForeignKey(
        'messaging.Message',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    related_review = models.ForeignKey(
        'reviews.Review',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    objects = NotificationManager()
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['notification_type']),
        ]
    
    def __str__(self):
        read_status = "Read" if self.is_read else "Unread"
        return f"{self.user.username} - {self.get_notification_type_display()} ({read_status})"
    
    def mark_as_read(self):
        """Mark this notification as read"""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
