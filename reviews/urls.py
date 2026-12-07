from django.urls import path

from reviews.views import ReviewCreateView, ReviewUpdateView, ReviewDeleteView, MyReviewsView

urlpatterns = [
    path('mine/', MyReviewsView.as_view(), name='my-reviews'),
    path('add/<int:loan_pk>/', ReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/edit/', ReviewUpdateView.as_view(), name='review-edit'),
    path('<int:pk>/delete/', ReviewDeleteView.as_view(), name='review-delete'),
]