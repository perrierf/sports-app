from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('schedule/', views.tv_schedule, name='schedule'),
    path('standings/', views.standings_view, name='standings'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('add-favorite/', views.add_favorite, name='add_favorite'),
]
