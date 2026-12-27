from django.db import models

# Create your models here.

from products.models import Product
from django.conf import settings
from django.db.models import Q
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST



class Order(models.Model):

    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='boutique_orders'
)

    # Customer information
    customer_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()

    # Order total amount
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Order creation date
    created_at = models.DateTimeField(auto_now_add=True)

    # Order status

    # Available order status options   
    STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Confirmed', 'Confirmed'),
    ('Shipped', 'Shipped'),
    ('Delivered', 'Delivered'),
    ('Cancelled', 'Cancelled'),
]
    
    status = models.CharField(
    max_length=30,
    choices=STATUS_CHOICES,
    default='Pending'
    )

    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"


class OrderItem(models.Model):

    # Each item belongs to one order
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    # Product selected by customer
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    # Save price at the time of ordering
    price = models.DecimalField(max_digits=10, decimal_places=2)

    # Selected product quantity
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"





