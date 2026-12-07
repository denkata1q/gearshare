from django.urls import path

from loans.views import (
    LoanCreateView, LoanDetailView, LoanUpdateView, LoanCancelView,
    LoanActionView, MyLoansView, IncomingLoansView,
)
urlpatterns = [
    path('mine/', MyLoansView.as_view(), name='my-loans'),
    path('incoming/', IncomingLoansView.as_view(), name='incoming-loans'),
    path('request/<int:item_pk>/', LoanCreateView.as_view(), name='loan-create'),
    path('<int:pk>/', LoanDetailView.as_view(), name='loan-detail'),
    path('<int:pk>/edit/', LoanUpdateView.as_view(), name='loan-edit'),
    path('<int:pk>/cancel/', LoanCancelView.as_view(), name='loan-cancel'),
    path('<int:pk>/action/<str:action>/', LoanActionView.as_view(), name='loan-action'),
]