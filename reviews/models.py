from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator, MinLengthValidator
from django.db.models import Q
from django.conf import settings
from common.models import TimeStampedModel
from loans.models import LoanRequest
from django.core.exceptions import ValidationError


# Create your models here.
class Review(TimeStampedModel):
    loan = models.OneToOneField(LoanRequest, on_delete=models.CASCADE, related_name='review')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1,'Rating must be at least 1.'), MaxValueValidator(5,'Rating cannot be more than 5.')])
    comment = models.TextField(
        validators=[MinLengthValidator(10, 'Comment must be at least 10 characters long.')],
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'review'
        verbose_name_plural = 'reviews'
        constraints = [
            models.CheckConstraint(
                condition=Q(rating__gte=1) & Q(rating__lte=5),
                            name='review_rating_1_to_5',
            ),
        ]

    def __str__(self):
        return f'{self.rating}/5 by {self.author} on {self.loan.item}'

    def get_absolute_url(self):
        return self.loan.item.get_absolute_url()

    def clean(self):
        super().clean()
        if self.loan_id and self.author_id:
            if self.loan.borrower_id != self.author_id:
                raise ValidationError('Only the borrower can review this loan.')
            if self.loan.status != 'returned':
                raise ValidationError('You can review a tool only after it has been returned.')
