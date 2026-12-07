

from django.db import models
from django.db.models import Q
from common.models import TimeStampedModel
from django.conf import settings
from django.core.validators import MinLengthValidator, MinValueValidator
from django.urls import reverse
from django.utils import timezone
from catalog.validators import validate_image_size


# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=50, unique=True,
                            validators=[MinLengthValidator(2)])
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


class ItemQuerySet(models.QuerySet):
    def available(self):
        return self.filter(is_available=True)

    def owned_by(self, user):
        return self.filter(owner=user)

    def search(self, query):
        return self.filter(Q(title__icontains=query)
                           | Q(description__icontains=query)
                           | Q(category__name__icontains=query)
                           | Q(tags__name__icontains=query)).distinct()


class Item(TimeStampedModel):
    class Condition(models.TextChoices):
        NEW = 'new', 'New'
        GOOD = 'good', 'Good'
        USED = 'used', 'Used'
        WORN = 'worn', 'Worn'

    title = models.CharField(max_length=100,
        validators=[MinLengthValidator(3,'Title must be at least 3 characters long.')])
    description = models.TextField()
    condition = models.CharField(max_length=10, choices=Condition.choices)
    deposit = models.DecimalField(max_digits=7, decimal_places=2,
                           validators=[MinValueValidator(0,'Deposit cannot be negative.')],)
    image = models.ImageField(upload_to='items/', blank=True,
                              validators=[validate_image_size],)
    is_available = models.BooleanField(default=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='items')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='items')
    tags = models.ManyToManyField(Tag, blank=True, related_name='items')

    objects = ItemQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'item'
        verbose_name_plural = 'items'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('item-detail', kwargs={'pk': self.pk})

    def upcoming_bookings(self):
        return self.loans.filter(status='approved', end_date__gte=timezone.localdate()).order_by('start_date')

    @property
    def is_on_loan(self):
        today = timezone.localdate()
        return self.loans.filter(status='approved', start_date__lte=today, end_date__gte=today).exists()
