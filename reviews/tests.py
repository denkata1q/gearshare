from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Category, Item
from loans.models import LoanRequest
from reviews.models import Review

UserModel = get_user_model()

class ReviewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner=UserModel.objects.create_user(username='owner',email='owner@test.com',password='pass')
        cls.borrower = UserModel.objects.create_user('borrower', 'borrower@test.com', 'pass')
        category = Category.objects.create(name='Camping',slug='camping')
        cls.item = Item.objects.create(
            title='Tent', description='Four person tent', condition='good',
            deposit=30, owner=cls.owner, category=category,
        )
        today=timezone.localdate()
        cls.returned_loan = LoanRequest.objects.create(
            item=cls.item, borrower=cls.borrower, status='returned',
            start_date=today - timedelta(days=10), end_date=today - timedelta(days=8),
        )
        cls.pending_loan = LoanRequest.objects.create(item=cls.item, borrower=cls.borrower,start_date=today+timedelta(days=1),end_date=today+timedelta(days=2))
    def test_borrower_can_review_returned_loan(self):
        self.client.force_login(self.borrower)
        response = self.client.post(
            reverse('review-create', kwargs={'loan_pk': self.returned_loan.pk}),
            {'rating': 5, 'comment': 'Stayed dry all weekend.'},
        )
        self.assertRedirects(response,self.item.get_absolute_url())
        self.assertEqual(Review.objects.get(loan=self.returned_loan).author, self.borrower)

    def test_cannot_review_before_return(self):
        self.client.force_login(self.borrower)
        response = self.client.get(reverse('review-create', kwargs={'loan_pk': self.pending_loan.pk}))
        self.assertEqual(response.status_code, 403)
