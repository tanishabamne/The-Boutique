from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import StitchingOrder, Measurement


class MeasurementInline(admin.StackedInline):
    model = Measurement
    extra = 0


@admin.register(StitchingOrder)
class StitchingOrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer',
        'attire',
        'fabric_option',
        'status',
        'delivery_boy',
        'created_at',
    )

    list_filter = ('status', 'fabric_option', 'attire')

    search_fields = ('customer__username', 'id')

    inlines = [MeasurementInline]