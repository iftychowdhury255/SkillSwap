from django.urls import path
from . import views

app_name = 'exchange'

urlpatterns = [
    path('matches/', views.UserMatchListView.as_view(), name='match_list'),
    path('potential-matches/', views.PotentialMatchListView.as_view(), name='potential_matches'),
    path('match/create/<int:offer_id>/<int:request_id>/', views.MatchCreateView.as_view(), name='match_create'),
    path('match/<int:pk>/', views.MatchDetailView.as_view(), name='match_detail'),
]
