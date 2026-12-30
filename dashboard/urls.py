from django.urls import path
from django.shortcuts import redirect
from . import views

urlpatterns = [
    # Admin login and dashboard
    path('login/', views.admin_login, name='custom_admin_login'),
    path('', views.admin_dashboard, name='custom_dashboard'),
    path('logout/', views.admin_logout, name='custom_admin_logout'),

    # Product management
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:pk>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', views.delete_product, name='delete_product'),

    # Order management URLs
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('orders/<int:pk>/update-status/', views.update_order_status, name='update_order_status'),

    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),


    # Stitching order management
    path(
        'stitching-orders/',
        views.stitching_order_list,
        name='stitching_order_list'
    ),

    path(
        'stitching-orders/<int:pk>/',
        views.stitching_order_detail,
        name='stitching_order_detail'
    ),

    path(
        'stitching-orders/<int:pk>/update/',
        views.update_stitching_status,
        name='update_stitching_status'
    ),

    # Contact Message Management
    path(
        'contact-messages/',
        views.contact_message_list,
        name='contact_message_list'
    ),

    path(
        'contact-messages/<int:pk>/',
        views.contact_message_detail,
        name='contact_message_detail'
    ),
]