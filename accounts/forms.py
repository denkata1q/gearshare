from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from accounts.models import Profile

UserModel = get_user_model()


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = (
            'username', 'email')
        labels = {
            'username': 'Username',
            'email': 'Email address', }
        help_texts = {
            'username': 'Letters, digits and @/./+/-/_ only.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'e.g. ivan_tools'
        self.fields['email'].widget.attrs['placeholder'] = 'e.g. you@example.com'
        self.fields['password1'].widget.attrs['placeholder'] = 'Password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Confirm Password'

    def clean_email(self):
        return self.cleaned_data['email'].lower()


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Username'
        self.fields['password'].widget.attrs['placeholder'] = 'Password'


class ProfileEditForm(forms.ModelForm):
    username = forms.CharField(
        disabled=True,
        required=False,
        help_text='Your username cannot be changed.'
    )
    email = forms.EmailField(
        disabled=True,
        required=False,
        help_text='Your email address cannot be changed.'
    )
    first_name = forms.CharField(max_length=30, required=False, help_text='First name.')
    last_name = forms.CharField(max_length=150, required=False, label='Last name')
    phone_number = forms.CharField(
        max_length=20,
        required=False,
        label='Phone number',
        validators=UserModel._meta.get_field('phone_number').validators,
    )

    class Meta:
        model = Profile
        fields = ('bio', 'city', 'avatar')
        labels = {
            'bio': 'About you',
            'city': 'City / neighbourhood',
            'avatar': 'Profile picture',
        }
        help_texts = {
            'avatar': 'JPG or PNG, up to 5 MB.',
        }
        widgets = {
            'bio': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'What tools do you have? What do you like to build?'}),
            'city': forms.TextInput(attrs={'placeholder': 'What city do you live in?'}),

        }

    field_order = ['username', 'email', 'first_name', 'last_name', 'phone_number', 'city', 'bio', 'avatar']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.instance.user
        self.fields['username'].initial = user.username
        self.fields['email'].initial = user.email
        self.fields['first_name'].initial = user.first_name
        self.fields['last_name'].initial = user.last_name
        self.fields['phone_number'].initial = user.phone_number
        self.fields['phone_number'].widget.attrs['placeholder'] = '+359888123456'

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone_number = self.cleaned_data['phone_number']
        if commit:
            user.save(update_fields=['first_name', 'last_name', 'phone_number'])
            profile.save()
        return profile
