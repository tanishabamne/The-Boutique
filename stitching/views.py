from django.shortcuts import render

# Create your views here.



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import StitchingOrder, Measurement

from datetime import date


@login_required
def stitching_home(request):
    # Show stitching service page
    return render(request, 'stitching/stitching_home.html')



@login_required
def book_stitching(request):

    if request.method == 'POST':

        # Get pickup date from the form
        pickup_date = request.POST.get('pickup_date')

        # Check if date is selected
        if not pickup_date:
            messages.error(request, 'Please select a pickup date.')
            return render(request, 'stitching/booking_form.html')

        # Convert string into Python date
        selected_date = date.fromisoformat(pickup_date)

        # Do not allow past dates
        if selected_date < date.today():
            messages.error(request, 'Past dates are not allowed.')
            return render(request, 'stitching/booking_form.html')

        # Get customer details
        attire = request.POST.get('attire')
        fabric_option = request.POST.get('fabric_option')

        # Save stitching booking
        order = StitchingOrder.objects.create(
            customer=request.user,
            attire=attire,
            fabric_option=fabric_option,
            design_image=request.FILES.get('design_image'),
            instructions=request.POST.get('instructions', ''),
            pickup_address=request.POST.get('pickup_address'),
            delivery_address=request.POST.get('delivery_address'),
            pickup_date=selected_date
        )

        # Save measurements
        Measurement.objects.create(
            order=order,
            bust=request.POST.get('bust') or 0,
            waist=request.POST.get('waist') or 0,
            hip=request.POST.get('hip') or 0,
            shoulder=request.POST.get('shoulder') or 0,
            sleeve_length=request.POST.get('sleeve_length') or 0,
            dress_length=request.POST.get('dress_length') or 0,
            neck=request.POST.get('neck', ''),
            unit=request.POST.get('unit', 'inches')
        )

        messages.success(
            request,
            'Your stitching request has been submitted!'
        )

        # Redirect to success page
        return redirect('stitching_success', pk=order.id)

    return render(request, 'stitching/booking_form.html')

@login_required
def stitching_success(request, pk):

    # Find booking belonging to the logged-in customer
    order = get_object_or_404(
        StitchingOrder,
        pk=pk,
        customer=request.user
    )

    # Show booking success page
    return render(
        request,
        'stitching/booking_success.html',
        {'order': order}
    )


@login_required
def my_stitching_orders(request):

    # Show only logged-in customer's stitching bookings
    orders = StitchingOrder.objects.filter(
        customer=request.user
    ).order_by('-created_at')

    return render(
        request,
        'stitching/my_stitching_orders.html',
        {'orders': orders}
    )
