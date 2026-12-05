from django.db import models

from django.conf import settings
from catalog.models import Item
from common.models import TimeStampedModel


# Create your models here.
class LoanRequest(TimeStampedModel):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='loans')
    borrower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='loans')
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('declined', 'Declined'),
            ('returned', 'Returned'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    message = models.TextField(max_length=500, blank=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'loan request'
        verbose_name_plural = 'loan requests'

    def __str__(self):
        return f'{self.borrower} → {self.item} ({self.start_date}–{self.end_date})'
