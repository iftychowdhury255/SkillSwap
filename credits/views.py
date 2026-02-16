from django.shortcuts import render
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import CreditTransaction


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
        return context
