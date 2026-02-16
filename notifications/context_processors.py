"""
Context processor for notifications.

Makes notification data available in all templates.
"""

def unread_notifications_context(request):
    """
    Add notifications to template context.
    
    Returns:
        dict with notifications data
    """
    if request.user.is_authenticated:
        from notifications.models import Notification
        
        unread_notifications = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).select_related('related_match', 'related_message', 'related_review')[:10]
        
        unread_count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        
        return {
            'unread_notifications': unread_notifications,
            'unread_notifications_count': unread_count,
        }
    
    return {
        'unread_notifications': [],
        'unread_notifications_count': 0,
    }
