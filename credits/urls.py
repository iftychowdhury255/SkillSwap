from django.urls import path
from . import views

app_name = 'credits'

urlpatterns = [
    path('history/', views.CreditTransactionListView.as_view(), name='transaction_list'),
]
