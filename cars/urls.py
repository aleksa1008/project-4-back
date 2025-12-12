from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_cars, name='car-list'),
    path('mine/', views.my_cars, name='my-cars'),
    path('<int:car_id>/', views.car_detail, name='car-detail'),
    path('create/', views.create_car, name='car-create'),
    path('<int:car_id>/update/', views.update_car, name='car-update'),
    path('<int:car_id>/delete/', views.delete_car, name='car-delete'),
    path('<int:car_id>/favorite/', views.toggle_favorite, name='car-favorite'),
    path('favorites/', views.list_favorites, name='favorites'),
]
