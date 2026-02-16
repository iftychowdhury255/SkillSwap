from django.db import models
from django.conf import settings


class MessageManager(models.Manager):
    """Custom manager for Message model"""
    
    def unread_for_user(self, user):
        """Get unread messages for a user"""
        return self.filter(receiver=user, is_read=False)
    
    def thread_between(self, user1, user2):
        """Get all messages between two users"""
        return self.filter(
            models.Q(sender=user1, receiver=user2) | models.Q(sender=user2, receiver=user1)
        ).order_by('sent_at')
    
    def get_conversations(self, user):
        """
        Get list of unique conversations for a user.
        Returns a list of dicts: {'other_user': user_obj, 'last_message': message_obj}
        Sorted by last message time descending.
        """
        from auth_user.models import CustomUser
        from django.db.models import Max
        
        # Get all users this user has conversed with
        sent_to = self.filter(sender=user).values_list('receiver', flat=True).distinct()
        received_from = self.filter(receiver=user).values_list('sender', flat=True).distinct()
        
        other_user_ids = set(list(sent_to) + list(received_from))
        conversations = []
        
        for other_id in other_user_ids:
            try:
                other_user = CustomUser.objects.get(id=other_id)
                last_message = self.filter(
                    models.Q(sender=user, receiver=other_user) | 
                    models.Q(sender=other_user, receiver=user)
                ).order_by('-sent_at').first()
                
                conversations.append({
                    'other_user': other_user,
                    'last_message': last_message
                })
            except CustomUser.DoesNotExist:
                continue
                
        # Sort by last message time descending
        conversations.sort(key=lambda x: x['last_message'].sent_at, reverse=True)
        return conversations


class Message(models.Model):
    """
    Message model for user-to-user communication.
    
    Supports thread-based conversations with read status tracking.
    """
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_messages'
    )
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)
    
    # Optional: Link to a match for context
    related_match = models.ForeignKey(
        'exchange.Match',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages'
    )
    
    objects = MessageManager()
    
    class Meta:
        ordering = ['sent_at']
        indexes = [
            models.Index(fields=['sender', 'receiver', 'sent_at']),
            models.Index(fields=['receiver', 'is_read']),
            models.Index(fields=['-sent_at']),
        ]
    
    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username}: {self.content[:30]}..."
    
    def mark_as_read(self):
        """Mark this message as read"""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])


# Optional: Channels consumer for real-time chat (if Django Channels is installed)
# This would go in messaging/consumers.py when implementing real-time features
