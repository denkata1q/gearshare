from django.contrib.auth import get_user_model
from django.views.generic import TemplateView

from catalog.models import Item
from loans.models import LoanRequest


class HomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['latest_items'] = Item.objects.available().select_related('category')[:6]
        context['items_count'] = Item.objects.count()
        context['members_count'] = get_user_model().objects.filter(is_active=True).count()
        context['loans_count'] = LoanRequest.objects.filter(
            status__in=[LoanRequest.Status.APPROVED, LoanRequest.Status.RETURNED]).count()
        return context
