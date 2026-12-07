from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class LoanParticipantRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        loan=self.get_object()
        user=self.request.user
        return user==loan.borrower or user==loan.item.owner

class LoanBorrowerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().borrower == self.request.user
