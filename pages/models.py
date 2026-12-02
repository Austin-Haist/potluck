from django.db import models


class Dish(models.Model):
    CATEGORIES = [('Main Dish', 'Main Dish'), ('Side Dish', 'Side Dish'), ('Dessert', 'Dessert'), ('Drinks', 'Drinks'), ('Other', 'Other')]
    name = models.CharField(max_length=100)
    dish = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORIES)

    def __str__(self):
        return self.dish
