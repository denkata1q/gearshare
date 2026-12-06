from django.urls import path

from catalog.views import (
    ItemListView, MyItemListView, ItemDetailView,
    ItemCreateView, ItemUpdateView, ItemDeleteView,
)

urlpatterns = [
    path('', ItemListView.as_view(), name='item-list'),
    path('add/', ItemCreateView.as_view(), name='item-create'),
    path('mine/', MyItemListView.as_view(), name='my-items'),
    path('<int:pk>/', ItemDetailView.as_view(), name='item-detail'),
    path('<int:pk>/edit/', ItemUpdateView.as_view(), name='item-edit'),
    path('<int:pk>/delete/', ItemDeleteView.as_view(), name='item-delete'),
]