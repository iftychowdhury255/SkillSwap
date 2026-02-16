"""
Context processor for credits.

Makes credit balance available in all templates.
"""

def credits_processor(request):
    """
    Add credit balance to template context.
    
    Returns:
        dict with credit balance
    """
    if request.user.is_authenticated:
        return {
            'user_credits': request.user.credits,
        }
    
    return {
        'user_credits': 0,
    }
