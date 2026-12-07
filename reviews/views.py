from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, UpdateView, DeleteView, ListView

from common.mixins import OwnerOrModeratorRequiredMixin
from loans.models import LoanRequest
from reviews.forms import ReviewCreateForm, ReviewEditForm, ReviewDeleteForm
from reviews.models import Review
# Create your views here.

class ReviewCreateView(LoginRequiredMixin, UserPassesTestMixin,SuccessMessageMixin,CreateView):
    form_class = ReviewCreateForm
    template_name = 'reviews/review_form.html'
    success_message ='Thanks! Your review was posted.'
    def test_func(self):
        self.loan=get_object_or_404(LoanRequest.objects.select_related('item__owner'), pk=self.kwargs['loan_pk'])
        return (
                self.loan.borrower == self.request.user
                and self.loan.status == 'returned'
                and not hasattr(self.loan, 'review')
        )
    def get_form_kwargs(self):
        kwargs=super().get_form_kwargs()
        kwargs['instance']=Review(loan=self.loan,author=self.request.user)
        return kwargs

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context['loan']=self.loan
        return context

class ReviewUpdateView(OwnerOrModeratorRequiredMixin, SuccessMessageMixin, UpdateView):
    queryset = Review.objects.select_related('loan__item','author')
    form_class = ReviewEditForm
    template_name = 'reviews/review_form.html'
    owner_field = 'author'
    success_message ='Your review was updated.'

class ReviewDeleteView(OwnerOrModeratorRequiredMixin, SuccessMessageMixin, DeleteView):
    queryset = Review.objects.select_related('loan__item','author')
    form_class = ReviewDeleteForm
    template_name = 'reviews/review_confirm_delete.html'
    owner_field = 'author'
    success_message ='Your review was deleted.'

    def get_form_kwargs(self):
        kwargs=super().get_form_kwargs()
        kwargs['instance']=self.object
        return kwargs

    def get_success_url(self):
        return self.object.get_absolute_url()

class MyReviewsView(LoginRequiredMixin, ListView):
    template_name = 'reviews/my_reviews.html'
    context_object_name = 'reviews'
    paginate_by = 10

    def get_queryset(self):
        return Review.objects.filter(author=self.request.user).select_related('loan__item', 'author')


