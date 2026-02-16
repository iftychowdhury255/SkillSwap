from django.urls import path
from . import views

app_name = 'skills'

urlpatterns = [
    # Skill Listings
    path('', views.skill_list, name='skill_list'),
    path('browse/', views.browse_skills, name='browse_skills'),
    
    # Skill Offers
    path('offers/', views.offer_list, name='offer_list'),
    path('offers/create/', views.offer_create, name='offer_create'),
    path('offers/<int:pk>/', views.offer_detail, name='offer_detail'),
    path('offers/<int:pk>/edit/', views.offer_edit, name='offer_edit'),
    path('offers/<int:pk>/delete/', views.offer_delete, name='offer_delete'),
    path('my-offers/', views.my_offers, name='my_offers'),
    
    # Skill Requests
    path('requests/', views.request_list, name='request_list'),
    path('requests/create/', views.request_create, name='request_create'),
    path('requests/<int:pk>/', views.request_detail, name='request_detail'),
    path('requests/<int:pk>/edit/', views.request_edit, name='request_edit'),
    path('requests/<int:pk>/delete/', views.request_delete, name='request_delete'),
    path('my-requests/', views.my_requests, name='my_requests'),
]