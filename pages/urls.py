from . import views
from django.urls import path

urlpatterns = [
    path('', views.HomeView.as_view(), name='root'),
    path('home', views.HomeView.as_view(), name='home'),
    path('signup/', views.SignupView.as_view(), name='signup'),
]
