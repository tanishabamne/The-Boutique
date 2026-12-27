from django.urls import path
from . import views

urlpatterns = [
    # path('home/', views.home, name='home'),
    path('', views.home, name='home'),  # Opens homepage at /
    path('women/', views.women, name='women'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('men/', views.men, name='men'),
    path('about/',views.about,name='about'),
    path('contact/', views.contact, name='contact'),

]