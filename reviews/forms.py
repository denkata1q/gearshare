from django import forms

from reviews.models import Review

RATING_CHOICES = [(i, f'{i} ★') for i in range(5, 0, -1)]

class ReviewBaseForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        labels={
            'rating': 'Your rating',
            'comment': 'Your experience',
        }
        help_texts={
            'comment': 'At least 10 characters. Was the tool in good shape? Was the owner helpful?',
        }
        widgets={
            'rating': forms.Select(choices=RATING_CHOICES),
            'comment': forms.Textarea(attrs={'rows': 4,'placeholder': 'Worked perfectly, battery lasted all day...'}),
        }
        error_messages={
            'rating': {'required': 'Please pick a rating.'},
            'comment': {'required': 'Please write a few words.'},
        }

class ReviewCreateForm(ReviewBaseForm):
    pass

class ReviewEditForm(ReviewBaseForm):
    pass

class ReviewDeleteForm(ReviewBaseForm):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            field.disabled=True
