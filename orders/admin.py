from django.contrib import admin

# Register your models here.

from .models import *


# Display individual order items
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


# Register Order in admin
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('customer_name', 'email', 'phone')
    inlines = [OrderItemInline]


# Register OrderItem separately
admin.site.register(OrderItem)

