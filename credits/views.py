from django.shortcuts import render, redirect
from django.views.generic import ListView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

from .models import CreditTransaction, CreditRequest
from .forms import CreditRequestForm


class CreditTransactionListView(LoginRequiredMixin, ListView):
    """View user's credit transaction history"""
    model = CreditTransaction
    template_name = 'credits/transaction_list.html'
    context_object_name = 'transactions'
    paginate_by = 20
    
    def get_queryset(self):
        return CreditTransaction.objects.filter(user=self.request.user).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_balance'] = self.request.user.credits
        context['credit_request_form'] = CreditRequestForm()
        return context


class CreditRequestView(LoginRequiredMixin, FormView):
    """Handle credit increase requests"""
    template_name = 'credits/transaction_list.html'
    form_class = CreditRequestForm
    success_url = '/credits/transactions/'
    
    def form_valid(self, form):
        user = self.request.user
        amount = form.cleaned_data['amount']
        reason = form.cleaned_data['reason']
        
        # Save to database
        credit_request = CreditRequest.objects.create(
            user=user,
            amount=amount,
            reason=reason
        )
        
        # Prepare email content
        subject = f'Credit Request from {user.username}'
        message = f"""
Credit Request Details:

User: {user.username}
Email: {user.email}
Current Credits: {user.credits}
Requested Amount: {amount} credits
Reason: {reason}

Please review and process this credit request in the Django admin panel at:
http://localhost:8000/admin/credits/creditrequest/{credit_request.id}/change/
        """
        
        try:
            # Send email to admin
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.ADMIN_EMAIL],
                fail_silently=False,
            )
            messages.success(
                self.request,
                f"Credit request sent successfully! Admin will review your request for {amount} credits."
            )
        except Exception as e:
            # We still saved it to DB, so it's not a total loss
            messages.success(
                self.request,
                f"Credit request submitted! (Note: admin email notification failed, but the request is logged)."
            )
        
        return redirect('credits:transaction_list')
