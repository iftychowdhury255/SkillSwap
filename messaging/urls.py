from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.ConversationListView.as_view(), name='conversation_list'),
    path('chat/<str:username>/', views.ChatDetailView.as_view(), name='chat'),
]
