from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('user/<str:username>/', views.ReviewListView.as_view(), name='review_list'),
    path('create/<int:match_id>/', views.ReviewCreateView.as_view(), name='review_create'),
]
