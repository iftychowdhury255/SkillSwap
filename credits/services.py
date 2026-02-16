from django.db import transaction
from django.core.exceptions import ValidationError
from .models import CreditTransaction


class CreditService:
    """
    Service layer for credit transactions.
    
    Handles all credit-related operations with atomic transactions
    to ensure data integrity.
    """
    
    @staticmethod
    @transaction.atomic
    def deduct_credits(user, amount, transaction_type, description='', related_match=None, related_review=None):
        """
        Deduct credits from a user's account.
        
        Args:
            user: CustomUser instance
            amount: Number of credits to deduct (positive integer)
            transaction_type: Type of transaction from TRANSACTION_TYPE_CHOICES
            description: Optional description
            related_match: Optional Match instance
            related_review: Optional Review instance
        
        Returns:
            CreditTransaction instance
        
        Raises:
            ValidationError if insufficient credits
        """
        if amount <= 0:
            raise ValidationError("Amount must be positive")
        
        if not user.has_sufficient_credits(amount):
            raise ValidationError(f"Insufficient credits. You have {user.credits}, need {amount}.")
        
        # Deduct credits
        user.credits -= amount
        user.save(update_fields=['credits'])
        
        # Log transaction
        transaction_log = CreditTransaction.objects.create(
            user=user,
            amount=-amount,  # Negative for deduction
            transaction_type=transaction_type,
            description=description or f"Deducted {amount} credit(s)",
            balance_after=user.credits,
            related_match=related_match,
            related_review=related_review
        )
        
        return transaction_log
    
    @staticmethod
    @transaction.atomic
    def add_credits(user, amount, transaction_type, description='', related_match=None, related_review=None):
        """
        Add credits to a user's account.
        
        Args:
            user: CustomUser instance
            amount: Number of credits to add (positive integer)
            transaction_type: Type of transaction from TRANSACTION_TYPE_CHOICES
            description: Optional description
            related_match: Optional Match instance
            related_review: Optional Review instance
        
        Returns:
            CreditTransaction instance
        """
        if amount <= 0:
            raise ValidationError("Amount must be positive")
        
        # Add credits
        user.credits += amount
        user.save(update_fields=['credits'])
        
        # Log transaction
        transaction_log = CreditTransaction.objects.create(
            user=user,
            amount=amount,  # Positive for addition
            transaction_type=transaction_type,
            description=description or f"Added {amount} credit(s)",
            balance_after=user.credits,
            related_match=related_match,
            related_review=related_review
        )
        
        return transaction_log
    
    @staticmethod
    def has_sufficient_credits(user, amount=1):
        """
        Check if user has sufficient credits.
        
        Args:
            user: CustomUser instance
            amount: Number of credits required
        
        Returns:
            Boolean
        """
        return user.has_sufficient_credits(amount)
    
    @staticmethod
    def get_transaction_history(user, limit=10):
        """
        Get transaction history for a user.
        
        Args:
            user: CustomUser instance
            limit: Number of transactions to return
        
        Returns:
            QuerySet of CreditTransaction
        """
        return CreditTransaction.objects.filter(user=user)[:limit]
