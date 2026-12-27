from django.urls import path
from . import views

urlpatterns = [
    path('', views.stitching_home, name='stitching_home'),
    path('book/', views.book_stitching, name='book_stitching'),
    path('success/<int:pk>/', views.stitching_success, name='stitching_success'),
    path('my-orders/', views.my_stitching_orders, name='my_stitching_orders'),
]
