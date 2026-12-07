from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q, Avg
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from reviews.models import Review
from catalog.forms import ItemCreateForm, ItemEditForm, ItemDeleteForm
from catalog.models import Item
from common.mixins import OwnerOrModeratorRequiredMixin, is_moderator
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views import View


# Create your views here.
class ItemListView(ListView):
    model = Item
    template_name = 'catalog/item_list.html'
    context_object_name = 'items'
    paginate_by = 9

    def get_queryset(self):
        queryset = Item.objects.select_related('owner', 'category')
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(Q(title__icontains=query)
                                       | Q(description__icontains=query)
                                       | Q(category__name__icontains=query)
                                       | Q(tags__name__icontains=query)).distinct()
        return queryset


class MyItemListView(LoginRequiredMixin, ListView):
    model = Item
    template_name = 'catalog/my_items.html'
    context_object_name = 'items'
    paginate_by = 10

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user).select_related('category')


class ItemDetailView(DetailView):
    template_name = 'catalog/item_detail.html'
    context_object_name = 'item'
    queryset = Item.objects.select_related('owner__profile', 'category').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        user_is_moderator = user.is_authenticated and is_moderator(user)
        reviews = Review.objects.filter(loan__item=self.object).select_related('author')
        context['can_manage'] = user.is_authenticated and (self.object.owner == user or user_is_moderator)
        context['user_is_moderator'] = user_is_moderator
        context['reviews'] = reviews
        context['average_rating'] = reviews.aggregate(avg=Avg('rating'))['avg']
        context['bookings'] = self.object.upcoming_bookings()
        context['is_favourite'] = user.is_authenticated and user.favourites.filter(pk=self.object.pk).exists()
        return context


class ItemCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = ItemCreateForm
    template_name = 'catalog/item_form.html'
    success_message = '"%(title)s" was added.'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ItemUpdateView(OwnerOrModeratorRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Item
    form_class = ItemEditForm
    template_name = 'catalog/item_form.html'
    success_message = '"%(title)s" was updated.'


class ItemDeleteView(OwnerOrModeratorRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Item
    form_class = ItemDeleteForm
    template_name = 'catalog/item_confirm_delete.html'
    success_url = reverse_lazy('my-items')
    success_message = '"%(title)s" was deleted.'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.object
        return kwargs


class FavouriteToggleView(LoginRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        item = get_object_or_404(Item, pk=pk)
        if request.user.favourites.filter(pk=item.pk).exists():
            request.user.favourites.remove(item)
            messages.info(request, f'"{item.title}" was removed from your favourites.')
        else:
            request.user.favourites.add(item)
            messages.success(request, f'"{item.title}" was saved to your favourites.')
        return redirect(item)


class FavouriteListView(LoginRequiredMixin, ListView):
    template_name = 'catalog/favourites.html'
    context_object_name = 'items'
    paginate_by = 9
    def get_queryset(self):
        return self.request.user.favourites.select_related('category')
