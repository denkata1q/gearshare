import logging
from datetime import timedelta
from smtplib import SMTPException

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from loans.models import LoanRequest

logger = logging.getLogger(__name__)

RETRY_OPTIONS = {
    'autoretry_for': (SMTPException, ConnectionError),
    'retry_backoff': True,
    'max_retries': 3,
}
def _get_loan(loan_id):
    return ( LoanRequest.objects
        .select_related('item__owner', 'borrower')
        .filter(pk=loan_id)
        .first())

@shared_task(**RETRY_OPTIONS)
def notify_owner_new_request(loan_id):
    loan = _get_loan(loan_id)
    if loan is None:
        logger.warning('Loan %s no longer exists, owner email skipped.', loan_id)
        return
    send_mail(
        subject=f'New request for your {loan.item.title}',
        message=(
            f'Hi {loan.item.owner.username},\n\n'
            f'{loan.borrower.username} wants to borrow "{loan.item.title}" '
            f'from {loan.start_date:%d %b} to {loan.end_date:%d %b %Y}.\n\n'
            f'Open "Requests for my tools" on GearShare to approve or decline it.'
        ),
        from_email=None,
        recipient_list=[loan.item.owner.email],
    )
    logger.info('New request email sent for loan %s.', loan_id)

@shared_task(**RETRY_OPTIONS)
def notify_borrower_status_change(loan_id):
    loan = _get_loan(loan_id)
    if loan is None:
        logger.warning('Loan %s no longer exists, status change email skipped.', loan_id)
        return
    send_mail(subject=f'Your request for {loan.item.title} was {loan.get_status_display().lower()}',
        message=(
            f'Hi {loan.borrower.username},\n\n'
            f'{loan.item.owner.username} {loan.get_status_display().lower()} your request '
            f'for "{loan.item.title}" ({loan.start_date:%d %b} – {loan.end_date:%d %b %Y}).'
        ),
        from_email=None,
        recipient_list=[loan.borrower.email],
    )
    logger.info('Status email (%s) sent for loan %s.', loan.status, loan_id)

@shared_task
def send_return_reminders():
    tomorrow = timezone.localdate() + timedelta(days=1)
    loans = (LoanRequest.objects.filter(status='approved', end_date=tomorrow)
        .select_related('item', 'borrower'))
    sent=0
    for loan in loans:
        send_mail(
            subject=f'Reminder: return {loan.item.title} tomorrow',
            message=(
                f'Hi {loan.borrower.username},\n\n'
                f'Your loan of "{loan.item.title}" ends tomorrow ({loan.end_date:%d %b %Y}). '
                f'Please arrange the return with the owner.'
            ),
            from_email=None,
            recipient_list=[loan.borrower.email],
        )
        sent += 1
    logger.info('Return reminders sent: %s', sent)
    return sent