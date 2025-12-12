from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.my_profile, name='my_profile'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('me/', views.me_view, name='me'),
    path('logout/', views.logout_view, name='logout'),
]
