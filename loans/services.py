from django.core.exceptions import ValidationError
from django.db import transaction
from loans.models import LoanRequest
from loans.tasks import notify_borrower_status_change

class LoanActionError(Exception):
    pass
class LoanService:
    @staticmethod
    def _require_owner(loan, user):
        if loan.item.owner != user:
            raise LoanActionError('Only owner can perform this action')

    @staticmethod
    def _require_status(loan,*allowed):
        if loan.status not in allowed:
            raise LoanActionError(f'This request is already {loan.get_status_display().lower()}.')

    @classmethod
    def approve(cls, loan, user):
        cls._require_owner(loan, user)
        cls._require_status(loan, LoanRequest.Status.PENDING)
        loan.status = LoanRequest.Status.APPROVED
        try:
            loan.full_clean()
        except ValidationError as error:
            raise LoanActionError(' '.join(error.messages))
        loan.save(update_fields=['status','updated_at'])
        transaction.on_commit(lambda: notify_borrower_status_change.delay(loan.pk))

    @classmethod
    def decline(cls, loan, user):
        cls._require_owner(loan, user)
        cls._require_status(loan, LoanRequest.Status.PENDING)
        loan.status = LoanRequest.Status.DECLINED
        loan.save(update_fields=['status','updated_at'])
        transaction.on_commit(lambda: notify_borrower_status_change.delay(loan.pk))

    @classmethod
    def mark_returned(cls, loan, user):
        cls._require_owner(loan, user)
        cls._require_status(loan, LoanRequest.Status.APPROVED)
        loan.status = LoanRequest.Status.RETURNED
        loan.save(update_fields=['status','updated_at'])

    @classmethod
    def cancel(cls, loan, user):
        if loan.borrower != user:
            raise LoanActionError('Only the borrower can cancel this request.')
        cls._require_status(loan, LoanRequest.Status.PENDING,LoanRequest.Status.APPROVED)
        loan.status = LoanRequest.Status.CANCELLED
        loan.save(update_fields=['status','updated_at'])

