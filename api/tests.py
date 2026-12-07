from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Category, Item

UserModel = get_user_model()
class ApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = UserModel.objects.create_user('owner', 'owner@test.com', 'pass')
        cls.other = UserModel.objects.create_user('other', 'other@test.com', 'pass')
        cls.category = Category.objects.create(name='Cleaning', slug='cleaning')
        cls.item = Item.objects.create(
            title='Pressure washer', description='130 bar', condition='good',
            deposit=40, owner=cls.owner, category=cls.category,
        )

    def test_anonymous_cannot_create_item(self):
        response = self.client.post('/api/items/', {
            'title': 'Hack', 'description': 'x', 'condition': 'good',
            'deposit': 5, 'category': self.category.pk,
        })
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_non_owner_cannot_update_item(self):
        self.client.force_authenticate(self.other)
        response = self.client.patch(f'/api/items/{self.item.pk}/', {'title': 'Mine now'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


