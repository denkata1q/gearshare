
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Item

UserModel = get_user_model()

class ItemViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = UserModel.objects.create_user('owner', 'owner@test.com', 'pass')
        cls.other=UserModel.objects.create_user('other', 'other@test.com', 'pass')
        cls.moderator=UserModel.objects.create_user('moderator', 'mod@test.com', 'pass')

        cls.moderator.groups.add(Group.objects.get(name='Moderators'))
        cls.category = Category.objects.create(name='Power tools', slug='power-tools')
        cls.item = Item.objects.create(
            title='Cordless drill', description='Strong drill', condition='good',
            deposit=20, owner=cls.owner, category=cls.category,
        )
    def test_anonymous_user_is_redirected_to_login_on_create(self):
        response = self.client.get(reverse('item-create'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('item-create')}")

    def test_create_sets_owner_and_redirects_to_detail(self):
        self.client.force_login(self.other)
        response=self.client.post(reverse('item-create'),{
            'title': 'Ladder', 'category': self.category.pk, 'condition': 'good',
            'deposit': '15.00', 'description': 'Three metre ladder', 'is_available': 'on',
        })
        item=Item.objects.get(title='Ladder')
        self.assertEqual(item.owner,self.other)
        self.assertRedirects(response,item.get_absolute_url())

    def test_non_owner_cannot_edit_item(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse('item-edit', kwargs={'pk': self.item.pk}))
        self.assertEqual(response.status_code, 403)

    def test_moderator_can_delete_another_users_item(self):
        self.client.force_login(self.moderator)
        self.client.post(reverse('item-delete', kwargs={'pk': self.item.pk}))
        self.assertFalse(Item.objects.filter(pk=self.item.pk).exists())


    def test_item_with_approved_loan_today_shows_on_loan(self):
        from django.utils import timezone
        from loans.models import LoanRequest

        today = timezone.localdate()
        LoanRequest.objects.create(item=self.item, borrower=self.other,
                                   start_date=today, end_date=today, status='approved')
        response = self.client.get(self.item.get_absolute_url())

        self.assertTrue(self.item.is_on_loan)
        self.assertContains(response, 'On loan')
        self.assertContains(response, 'Booked dates')
