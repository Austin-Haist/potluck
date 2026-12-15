from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, CreateView
from django.urls import reverse_lazy
from .models import Dish
from .forms import DishForm


class DashboardView(TemplateView):
    template_name = 'pages/dashboard.html'


class HomeView(TemplateView):
    template_name = 'pages/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['dishes'] = Dish.objects.order_by('id')
        return context


class SignupView(LoginRequiredMixin, CreateView):
    template_name = 'pages/signup.html'
    form_class = DishForm
    success_url = reverse_lazy('home')


class RegisterView(CreateView):
    template_name = "pages/register.html"
    form_class = UserCreationForm
    success_url = reverse_lazy("login")
