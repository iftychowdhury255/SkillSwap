from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages

from .models import Notification


class NotificationListView(LoginRequiredMixin, ListView):
    """View all notifications for the user"""
    model = Notification
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications'
    paginate_by = 20
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    def get(self, request, *args, **kwargs):
        # Mark all unread notifications as read when the page is visited
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return super().get(request, *args, **kwargs)


class MarkNotificationReadView(LoginRequiredMixin, View):
    """Mark a specific notification as read"""
    
    def post(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk, user=request.user)
        notification.mark_as_read()
        return redirect('notifications:notification_list')


class MarkAllReadView(LoginRequiredMixin, View):
    """Mark all unread notifications for the user as read"""
    
    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        messages.success(request, "All notifications marked as read.")
        return redirect('notifications:notification_list')
