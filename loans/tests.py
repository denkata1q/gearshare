from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Category, Item
from loans.models import LoanRequest
from loans.services import LoanService, LoanActionError

UserModel = get_user_model()
def days_from_today(days):
    return timezone.localdate() + timedelta(days=days)

class LoanTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = UserModel.objects.create_user(username='owner', email='owner@test.com', password='pass')
        cls.borrower=UserModel.objects.create_user(username='borrower', email='borrower@test.com', password='pass')
        cls.stranger=UserModel.objects.create_user(username='stranger', email='stranger@test.com', password='pass')
        category=Category.objects.create(name='Garden', slug='garden')
        cls.item = Item.objects.create(
            title='Lawn mower', description='Electric mower', condition='good',
            deposit=40, owner=cls.owner, category=category,
        )

class LoanModelTest(LoanTestBase):
    def test_end_date_before_start_date_is_rejected(self):
        loan = LoanRequest(item=self.item, borrower=self.borrower,
                           start_date=days_from_today(5), end_date=days_from_today(2))

        with self.assertRaises(ValidationError):
            loan.full_clean()

    def test_owner_cannot_borrow_own_item(self):
        loan = LoanRequest(item=self.item, borrower=self.owner,
                           start_date=days_from_today(1), end_date=days_from_today(2))

        with self.assertRaises(ValidationError):
            loan.full_clean()

    def test_overlapping_approved_loan_is_rejected(self):
        LoanRequest.objects.create(item=self.item, borrower=self.stranger, status='approved',
                                   start_date=days_from_today(1), end_date=days_from_today(5))
        loan = LoanRequest(item=self.item, borrower=self.borrower,
                           start_date=days_from_today(3), end_date=days_from_today(7))

        with self.assertRaises(ValidationError):
            loan.full_clean()

class LoanServiceTest(LoanTestBase):
    def test_only_owner_can_approve(self):
        loan = LoanRequest.objects.create(item=self.item, borrower=self.borrower,start_date=days_from_today(1), end_date=days_from_today(2))
        with self.assertRaises(LoanActionError):
            LoanService.approve(loan,self.borrower)

class LoanViewTests(LoanTestBase):
    def test_new_request_emails_the_owner(self):
        self.client.force_login(self.borrower)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse('loan-create', kwargs={'item_pk': self.item.pk}), {
                'start_date': days_from_today(1).isoformat(),
                'end_date': days_from_today(2).isoformat(),
            })
        self.assertTrue(LoanRequest.objects.filter(item=self.item,borrower=self.borrower).exists())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['owner@test.com'])