from django import forms

from catalog.models import Item
class ItemBaseForm(forms.ModelForm):
    class Meta:
        model = Item
        fields=(
            'title','category','condition','deposit','description','tags','image','is_available')
        labels={
            'title': 'Tool name',
            'deposit': 'Deposit (€)',
            'is_available': 'Available for lending',
            'image': 'Photo',
        }
        help_texts={
            'deposit': 'Refunded when the tool is returned in the same condition.',
            'tags': 'Pick everything that fits.',
            'image': 'JPG or PNG, up to 5 MB.',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Bosch cordless drill'}),
            'description': forms.Textarea(
                attrs={'rows': 5, 'placeholder': 'What is included, how to use it, any quirks...'}),
            'deposit': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'tags': forms.CheckboxSelectMultiple,
        }
        error_messages = {
            'title': {'required': 'Give your tool a name.'},
            'description': {'required': 'Please describe the tool.'},
        }

class ItemCreateForm(ItemBaseForm):
    pass
class ItemEditForm(ItemBaseForm):
    pass
class ItemDeleteForm(ItemBaseForm):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            field.disabled=True