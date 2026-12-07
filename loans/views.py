from http.client import responses

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.db import transaction
from loans.tasks import notify_owner_new_request
from catalog.models import Item
from loans.forms import LoanRequestForm
from loans.mixins import LoanParticipantRequiredMixin, LoanBorrowerRequiredMixin
from loans.models import LoanRequest
from loans.services import LoanService, LoanActionError

class LoanCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = LoanRequestForm
    template_name = 'loans/loan_form.html'
    success_message = 'Loan Request Created!'
    def dispatch(self, request, *args, **kwargs):
        self.item = get_object_or_404(Item.objects.select_related('owner'), pk=kwargs['item_pk'])
        return super().dispatch(request,*args,**kwargs)

    def get_form_kwargs(self):
        kwargs=super().get_form_kwargs()
        kwargs['instance']=LoanRequest(item=self.item,borrower=self.request.user)
        return kwargs

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context['item']=self.item
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        loan_id = self.object.pk
        transaction.on_commit(lambda: notify_owner_new_request.delay(loan_id))
        return response

class LoanDetailView(LoanParticipantRequiredMixin, DetailView):
    template_name = 'loans/loan_detail.html'
    context_object_name = 'loan'
    queryset = LoanRequest.objects.select_related('item__owner', 'borrower')

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context['is_owner']=self.object.item.owner==self.request.user
        context['is_borrower']=self.object.borrower==self.request.user
        return context

class LoanUpdateView(LoanBorrowerRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = LoanRequestForm
    template_name = 'loans/loan_form.html'
    success_message = 'The dates were updated.'

    def get_queryset(self):
        return LoanRequest.objects.filter(status='pending').select_related('item')

class LoanCancelView(LoanBorrowerRequiredMixin,DetailView):
    template_name = 'loans/loan_confirm_cancel.html'
    context_object_name = 'loan'
    queryset = LoanRequest.objects.select_related('item')

    def post(self,request,*args,**kwargs):
        loan=self.get_object()
        try:
            LoanService.cancel(loan, request.user)
            messages.success(request, 'The request was cancelled.')
        except LoanActionError as error:
            messages.error(request, str(error))
        return redirect(loan)

class LoanActionView(LoginRequiredMixin,View):
    http_method_names = ['post']
    actions={
        'approve': (LoanService.approve,'The request was approved.'),
        'decline': (LoanService.decline,'The request was declined.'),
        'return':  (LoanService.mark_returned,'The request was returned.')
    }
    def post(self,request,pk,action):
        if action not in self.actions:
            raise Http404()
        loan= get_object_or_404(LoanRequest.objects.select_related('item__owner'), pk=pk)
        handler,success_text=self.actions[action]
        try:
            handler(loan,request.user)
            messages.success(request, success_text)
        except LoanActionError as error:
            messages.error(request, str(error))
        return redirect(loan)

class MyLoansView(LoginRequiredMixin,ListView):
    template_name = 'loans/my_loans.html'
    context_object_name = 'loans'
    paginate_by = 10
    def get_queryset(self):
        return LoanRequest.objects.filter(borrower=self.request.user).select_related('item__owner')

class IncomingLoansView(LoginRequiredMixin, ListView):
    template_name = 'loans/incoming_loans.html'
    context_object_name = 'loans'
    paginate_by = 10
    def get_queryset(self):
        queryset = LoanRequest.objects.filter(item__owner=self.request.user).select_related('item', 'borrower')
        status = self.request.GET.get('status')
        if status in ('pending','approved'):
            queryset = queryset.filter(status=status)
        return queryset