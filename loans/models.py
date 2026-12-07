from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Q, F
from django.urls import reverse

from loans.validators import validate_not_in_past
from django.conf import settings
from catalog.models import Item
from common.models import TimeStampedModel


# Create your models here.
class LoanRequest(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        DECLINED = 'declined', 'Declined'
        RETURNED = 'returned', 'Returned'
        CANCELLED = 'cancelled', 'Cancelled'

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='loans')
    borrower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='loans')
    start_date = models.DateField(validators=[validate_not_in_past])
    end_date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    message = models.TextField(max_length=500, blank=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'loan request'
        verbose_name_plural = 'loan requests'
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F('start_date')), name='loan_end_after_start_date')]

    def __str__(self):
        return f'{self.borrower} → {self.item} ({self.start_date}–{self.end_date})'

    def get_absolute_url(self):
        return reverse('loan-detail', kwargs={'pk': self.pk})

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': 'End date must be after start date.'})
        if self.item_id and self.borrower_id and self.item.owner_id == self.borrower_id:
            raise ValidationError('You cannot borrow your own item.')
        if self.item_id and self.start_date and self.end_date:
            overlapping = LoanRequest.objects.filter(item_id=self.item_id,
                                                     status=self.Status.APPROVED,
                                                     start_date__lte=self.end_date,
                                                     end_date__gte=self.start_date).exclude(pk=self.pk)

            if overlapping.exists():
                raise ValidationError('This item is already booked for these dates.')
