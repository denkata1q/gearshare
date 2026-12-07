from rest_framework.permissions import BasePermission, SAFE_METHODS
from common.mixins import is_moderator

class IsOwnerOrReadOnly(BasePermission):
    message = 'Only the owner or a moderator can change this.'
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.owner == request.user or is_moderator(request.user)