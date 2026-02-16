from .models import Notification


class NotificationService:
    """
    Service layer for creating notifications.
    
    Centralizes notification creation logic.
    """
    
    @staticmethod
    def notify_match_created(match, recipient):
        """
        Notify user when a match is created.
        
        Args:
            match: Match instance
            recipient: User to notify
        """
        if match.created_by == recipient:
            message = f"You created a match with {match.offerer.username if recipient == match.requester else match.requester.username} for {match.skill_name}"
        else:
            message = f"{match.created_by.username} wants to match with you for {match.skill_name}!"
        
        Notification.objects.create(
            user=recipient,
            notification_type='match_created',
            message=message,
            related_match=match
        )
    
    @staticmethod
    def notify_message_received(message):
        """
        Notify user when they receive a message.
        
        Args:
            message: Message instance
        """
        Notification.objects.create(
            user=message.receiver,
            notification_type='message_received',
            message=f"New message from {message.sender.username}",
            related_message=message
        )
    
    @staticmethod
    def notify_review_received(review):
        """
        Notify user when they receive a review.
        
        Args:
            review: Review instance
        """
        star_display = "⭐" * review.rating
        Notification.objects.create(
            user=review.reviewee,
            notification_type='review_received',
            message=f"{review.reviewer.username} left you a {star_display} review!",
            related_review=review
        )
    
    @staticmethod
    def notify_match_accepted(match, recipient):
        """
        Notify user when their match is accepted.
        
        Args:
            match: Match instance
            recipient: User to notify
        """
        other_user = match.offerer if recipient == match.requester else match.requester
        Notification.objects.create(
            user=recipient,
            notification_type='match_accepted',
            message=f"{other_user.username} accepted your match for {match.skill_name}!",
            related_match=match
        )
    
    @staticmethod
    def notify_match_completed(match, recipient):
        """
        Notify user when a match is completed.
        
        Args:
            match: Match instance
            recipient: User to notify
        """
        Notification.objects.create(
            user=recipient,
            notification_type='match_completed',
            message=f"Your match for {match.skill_name} has been completed! Don't forget to leave a review.",
            related_match=match
        )
    
    @staticmethod
    def notify_credit_earned(user, amount, reason):
        """
        Notify user when they earn credits.
        
        Args:
            user: User who earned credits
            amount: Number of credits earned
            reason: Reason for earning credits
        """
        Notification.objects.create(
            user=user,
            notification_type='credit_earned',
            message=f"You earned {amount} credit(s) for {reason}!"
        )
    
    @staticmethod
    def create_system_notification(user, message):
        """
        Create a system notification.
        
        Args:
            user: User to notify
            message: Notification message
        """
        Notification.objects.create(
            user=user,
            notification_type='system',
            message=message
        )
