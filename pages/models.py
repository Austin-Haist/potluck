from django.conf import settings
from django.db import models


class Potluck(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='potlucks')

    def __str__(self):
        return self.title


class Dish(models.Model):
    CATEGORIES = [('Main Dish', 'Main Dish'), ('Side Dish', 'Side Dish'), ('Dessert', 'Dessert'), ('Drinks', 'Drinks'), ('Other', 'Other')]
    potluck = models.ForeignKey(Potluck, on_delete=models.CASCADE, related_name='dishes')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    dish = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORIES)

    def __str__(self):
        return self.dish
