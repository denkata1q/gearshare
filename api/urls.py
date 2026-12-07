from rest_framework.routers import DefaultRouter

from api.views import ItemViewSet, LoanViewSet

router = DefaultRouter()
router.register('items', ItemViewSet, basename='api-item')
router.register('loans', LoanViewSet, basename='api-loan')

urlpatterns = router.urls