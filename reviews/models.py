from django.db import models

from django.conf import settings
from common.models import TimeStampedModel
from loans.models import LoanRequest


# Create your models here.
class Review(TimeStampedModel):
    loan = models.OneToOneField(LoanRequest, on_delete=models.CASCADE, related_name='review')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'review'
        verbose_name_plural = 'reviews'

    def __str__(self):
        return f'{self.rating}/5 by {self.author} on {self.loan.item}'
