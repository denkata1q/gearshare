from django.db.models import Avg, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from api.permissions import IsOwnerOrReadOnly
from api.serializers import ItemSerializer, LoanSerializer
from catalog.models import Item
from loans.models import LoanRequest
from loans.services import LoanService, LoanActionError

# Create your views here.
class ItemViewSet(viewsets.ModelViewSet):
    queryset = (
        Item.objects
        .select_related('owner', 'category')
        .prefetch_related('tags')
        .annotate(avg_rating=Avg('loans__review__rating'))
    )
    serializer_class = ItemSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,IsOwnerOrReadOnly)
    filterset_fields = ['category', 'condition', 'is_available']
    search_fields = ['title', 'description']
    ordering_fields = ['deposit', 'created_at','avg_rating']

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class LoanViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status']
    ordering_fields = ['start_date', 'created_at']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return LoanRequest.objects.none()
        user = self.request.user
        return LoanRequest.objects.filter(Q(borrower=user) | Q(item__owner=user)).select_related('item','borrower')

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        loan = self.get_object()
        try:
            LoanService.approve(loan, request.user)
        except LoanActionError as error:
            return Response({'detail': str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(loan).data)
