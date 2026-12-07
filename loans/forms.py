from django import forms

from loans.models import LoanRequest


class LoanRequestForm(forms.ModelForm):
    class Meta:
        model = LoanRequest
        fields = ('start_date', 'end_date', 'message')
        labels = {'start_date': 'From', 'end_date': 'Until', 'message': 'Message to the owner'}
        help_texts = {
            'end_date': 'The last day you will have the tool.',
            'message': 'Optional – what is it for, when can you pick it up?',
        }
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'},format='%Y-%m-%d'),
            'end_date': forms.DateInput(attrs={'type': 'date'},format='%Y-%m-%d'),
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Hi! I need it for a weekend project...'}),
        }
