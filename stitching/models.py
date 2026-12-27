from django.db import models

# Create your models here.



from django.db import models
from django.contrib.auth.models import User


class StitchingOrder(models.Model):

    FABRIC_CHOICES = [
        ('own', 'Customer Own Fabric'),
        ('boutique', 'Boutique Fabric'),
    ]

    
    STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Confirmed', 'Confirmed'),
    ('Stitching', 'Stitching In Progress'),
    ('Ready', 'Ready for Delivery'),
    ('Delivered', 'Delivered'),
]
    

    ATTIRE_CHOICES = [
        ('Kurti', 'Kurti'),
        ('Blouse', 'Blouse'),
        ('Salwar Suit', 'Salwar Suit'),
        ('Lehenga', 'Lehenga'),
        ('Gown', 'Gown'),
        ('Sharara', 'Sharara'),
        ('Other', 'Other'),
    ]

    # Customer who placed the booking
    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='stitching_orders'
    )

    # Dress information
    attire = models.CharField(max_length=50, choices=ATTIRE_CHOICES)
    fabric_option = models.CharField(
        max_length=20,
        choices=FABRIC_CHOICES
    )

    # Reference design uploaded by customer
    design_image = models.ImageField(
        upload_to='stitching/designs/',
        blank=True,
        null=True
    )

    instructions = models.TextField(blank=True)

    # Customer addresses
    pickup_address = models.TextField()
    delivery_address = models.TextField()

    pickup_date = models.DateField(blank=True, null=True)

    # Admin can assign delivery person
    delivery_boy = models.CharField(
        max_length=100,
        blank=True
    )

    # Charges
    stitching_charges = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    # Booking progress
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Stitching #{self.id} - {self.customer.username}"


class Measurement(models.Model):

    # One booking has one measurement record
    order = models.OneToOneField(
        StitchingOrder,
        on_delete=models.CASCADE,
        related_name='measurement'
    )

    bust = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    waist = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hip = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    shoulder = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    sleeve_length = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    dress_length = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Extra measurement details
    neck = models.CharField(max_length=100, blank=True)
    unit = models.CharField(max_length=10, default='inches')

    def __str__(self):
        return f"Measurements - Order #{self.order.id}"

