from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
def is_moderator(user):
    return user.is_superuser or user.groups.filter(name='Moderators').exists()

class OwnerOrModeratorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        user = self.request.user
        return obj.owner == user or is_moderator(user)