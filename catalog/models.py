from django.db import models
from django.db.models import DecimalField
from common.models import TimeStampedModel
from django.conf import settings


# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(max_length=500, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'category'
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'tag'
        verbose_name_plural = 'tags'

    def __str__(self):
        return self.name


class Item(TimeStampedModel):
    title = models.CharField(max_length=100)
    description = models.TextField()
    condition = models.CharField(
        max_length=10,
        choices=[
            ('new', 'New'),
            ('good', 'Good'),
            ('used', 'Used'),
            ('worn', 'Worn'),
        ])
    deposit = DecimalField(max_digits=7, decimal_places=2)
    image = models.ImageField(upload_to='items/', blank=True)
    is_available = models.BooleanField(default=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='items')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='items')
    tags = models.ManyToManyField(Tag, blank=True, related_name='items')
    favourite_by = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='favourite_items')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'item'
        verbose_name_plural = 'items'

    def __str__(self):
        return self.title
