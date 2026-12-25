from django.contrib.auth import views as auth_views
from . import views
from django.urls import path

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="pages/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path('', views.DashboardView.as_view(), name='root'),
    path('home', views.HomeView.as_view(), name='home'),
    path('potluck/<int:pk>/', views.HomeView.as_view(), name='potluck_menu'),
    path('signup/', views.SignupView.as_view(), name='signup'),
    path('potluck/add/', views.CreatePotluckView.as_view(), name='add_potluck'),
    path('potluck/<int:pk>/members/', views.ManageMembersView.as_view(), name='manage_members'),
    path('potluck/<int:pk>/delete/', views.DeletePotluckView.as_view(), name='delete_potluck'),
    path('dish/<int:pk>/edit/', views.EditDishView.as_view(), name='edit_dish'),
    path('dish/<int:pk>/delete/', views.DeleteDishView.as_view(), name='delete_dish'),
]
