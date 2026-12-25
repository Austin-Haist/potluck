from django import forms
from .models import Dish, Potluck


class DishForm(forms.ModelForm):
    class Meta:
        model = Dish
        fields = ['potluck', 'name', 'dish', 'category']
        labels = {'name': 'Your name', 'dish': 'Dish you are bringing', 'category': 'Food category'}


class EditDishForm(DishForm):
    class Meta(DishForm.Meta):
        fields = ['name', 'dish', 'category']


class PotluckForm(forms.ModelForm):
    class Meta:
        model = Potluck
        fields = ['title', 'description']
