from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView
from django.urls import reverse, reverse_lazy
from .models import Dish, Potluck
from .forms import DishForm, EditDishForm, PotluckForm


# Only assigned members can access a potluck. Administrators see all events.
def available_potlucks(user):
    if not user.is_authenticated:
        return Potluck.objects.none()
    if user.is_staff:
        return Potluck.objects.all()
    return Potluck.objects.filter(members=user)


class DashboardView(TemplateView):
    template_name = 'pages/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['potlucks'] = available_potlucks(self.request.user).order_by('id')
        return context


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'pages/home.html'

    def get(self, request, *args, **kwargs):
        if 'pk' not in kwargs:
            return redirect('root')
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        potluck = get_object_or_404(available_potlucks(self.request.user), pk=self.kwargs['pk'])
        context['potluck'] = potluck
        context['dishes'] = potluck.dishes.order_by('id')
        return context


class SignupView(LoginRequiredMixin, CreateView):
    template_name = 'pages/signup.html'
    form_class = DishForm

    def get_initial(self):
        initial = super().get_initial()
        initial['potluck'] = self.request.GET.get('potluck')
        return initial

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['potluck'].queryset = available_potlucks(self.request.user).order_by('title')
        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['has_potlucks'] = available_potlucks(self.request.user).exists()
        return context

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('potluck_menu', kwargs={'pk': self.object.potluck_id})


class RegisterView(CreateView):
    template_name = 'pages/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')


# Only administrators can create or delete potlucks.
class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class CreatePotluckView(AdminRequiredMixin, CreateView):
    template_name = 'pages/potluck_form.html'
    form_class = PotluckForm
    success_url = reverse_lazy('root')


class DeletePotluckView(AdminRequiredMixin, DeleteView):
    model = Potluck
    template_name = 'pages/confirm_delete.html'
    success_url = reverse_lazy('root')


# Users can manage their own dishes. Administrators can manage all dishes.
class DishOwnerMixin(LoginRequiredMixin):
    model = Dish

    def get_queryset(self):
        if self.request.user.is_staff:
            return Dish.objects.all()
        return Dish.objects.filter(owner=self.request.user, potluck__members=self.request.user)

    def get_success_url(self):
        return reverse('potluck_menu', kwargs={'pk': self.object.potluck_id})


class EditDishView(DishOwnerMixin, UpdateView):
    form_class = EditDishForm
    template_name = 'pages/signup.html'


class DeleteDishView(DishOwnerMixin, DeleteView):
    template_name = 'pages/confirm_delete.html'


class ManageMembersView(AdminRequiredMixin, TemplateView):
    template_name = 'pages/manage_members.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        potluck = get_object_or_404(Potluck, pk=self.kwargs['pk'])
        accounts = get_user_model().objects.filter(is_staff=False).order_by('username')
        context['potluck'] = potluck
        context['accounts'] = accounts
        context['member_ids'] = list(potluck.members.values_list('id', flat=True))
        return context

    def post(self, request, *args, **kwargs):
        potluck = get_object_or_404(Potluck, pk=self.kwargs['pk'])
        action = request.POST.get('action')
        member_id = request.POST.get('member', '')
        if action not in ['add', 'remove'] or not member_id.isascii() or not member_id.isdecimal():
            return HttpResponseBadRequest('Invalid membership request.')
        account = get_object_or_404(get_user_model(), pk=member_id, is_staff=False)

        if action == 'add':
            potluck.members.add(account)
        else:
            potluck.members.remove(account)

        return redirect('manage_members', pk=potluck.pk)
