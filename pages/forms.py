from django import forms
from .models import Dish


class DishForm(forms.ModelForm):
    class Meta:
        model = Dish
        fields = ['name', 'dish', 'category']
        labels = {'name': 'Your name', 'dish': 'Dish you are bringing', 'category': 'Food category'}
