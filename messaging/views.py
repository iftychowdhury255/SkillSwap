from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q

from .models import Message
from .forms import MessageForm
from exchange.models import Match


class ConversationListView(LoginRequiredMixin, ListView):
    """List of all conversations for the user"""
    template_name = 'messaging/conversation_list.html'
    context_object_name = 'conversations'
    paginate_by = 20  # Add pagination
    
    def get_queryset(self):
        try:
            return Message.objects.get_conversations(self.request.user)
        except Exception as e:
            print(f"Error loading conversations: {str(e)}")
            return []

    def get(self, request, *args, **kwargs):
        # Mark all incoming unread messages as read when the inbox is visited
        Message.objects.filter(receiver=request.user, is_read=False).update(is_read=True)
        return super().get(request, *args, **kwargs)


class ChatDetailView(LoginRequiredMixin, DetailView):
    """Chat interface with another user"""
    template_name = 'messaging/chat.html'
    context_object_name = 'other_user'
    
    def get_object(self):
        from auth_user.models import CustomUser
        username = self.kwargs.get('username')
        return get_object_or_404(CustomUser, username=username)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        other_user = self.get_object()
        
        try:
            # Get messages between these two users
            chat_messages = Message.objects.filter(
                (Q(sender=self.request.user) & Q(receiver=other_user)) |
                (Q(sender=other_user) & Q(receiver=self.request.user))
            ).select_related('sender', 'receiver').order_by('sent_at')
            
            # Mark incoming messages as read
            unread_messages = chat_messages.filter(receiver=self.request.user, is_read=False)
            unread_messages.update(is_read=True)
            
            context['chat_messages'] = chat_messages
            context['form'] = MessageForm()
            
            # Check if there is an active match between them
            context['active_match'] = Match.objects.filter(
                (Q(offer__user=self.request.user) & Q(request__user=other_user)) |
                (Q(offer__user=other_user) & Q(request__user=self.request.user)),
                status='accepted'
            ).select_related('offer__skill', 'offer__user', 'request__user').first()
            
        except Exception as e:
            print(f"Error loading chat: {str(e)}")
            context['chat_messages'] = []
            context['form'] = MessageForm()
            context['active_match'] = None
            context['error_message'] = 'Unable to load chat messages. Please try again.'
        
        return context
    
    def post(self, request, *args, **kwargs):
        other_user = self.get_object()
        form = MessageForm(request.POST)
        
        if form.is_valid():
            try:
                message = form.save(commit=False)
                message.sender = request.user
                message.receiver = other_user
                
                # Link to match if exists
                active_match = Match.objects.filter(
                    (Q(offer__user=self.request.user) & Q(request__user=other_user)) |
                    (Q(offer__user=other_user) & Q(request__user=self.request.user)),
                    status='accepted'
                ).first()
                
                if active_match:
                    message.related_match = active_match
                    
                message.save()
                messages.success(request, 'Message sent successfully!')
                
            except Exception as e:
                print(f"Error sending message: {str(e)}")
                messages.error(request, 'Failed to send message. Please try again.')
            
            return redirect('messaging:chat', username=other_user.username)
        
        return self.get(request, *args, **kwargs)
