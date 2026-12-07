from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from catalog.validators import validate_image_size
from common.models import TimeStampedModel


# Create your models here.
class AppUser(AbstractUser):
    email = models.EmailField(unique=True,
                              error_messages={'unique': 'A user with that email already exists.'}, )
    phone_number = models.CharField(max_length=20, blank=True,
                                    validators=[
                                        RegexValidator(regex=r'^\+?1?\d{7,15}$', message='Enter a valid phone number')])
    favourites = models.ManyToManyField(
        'catalog.Item',
        related_name='favourited_by',
        blank=True,
    )

    class Meta:
        ordering = ('username',)
        verbose_name = 'user'
        verbose_name_plural = 'users'

    def __str__(self):
        return self.username


class Profile(TimeStampedModel):
    user = models.OneToOneField(AppUser, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    city = models.CharField(max_length=50, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True,validators=[validate_image_size])

    class Meta:
        ordering = ['-created_at', ]
        verbose_name = 'profile'
        verbose_name_plural = 'profiles'

    def __str__(self):
        return self.user.username
