
from django.shortcuts import render, redirect , get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db.models import Sum ,Q
from django.views.decorators.http import require_POST

from products.models import Product,ContactMessage
from orders.models import Order

from django.contrib import messages
from .forms import ProductForm

# Import stitching booking and measurement models
from stitching.models import StitchingOrder, Measurement


# Check whether the logged-in user is an admin.
def is_admin(user):
    return user.is_authenticated and user.is_staff


# Admin Login
def admin_login(request):

    # Redirect an already logged-in admin to dashboard.
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('custom_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        # Only staff users can access the admin panel.
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('custom_dashboard')

        return render(request, 'dashboard/admin_login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'dashboard/admin_login.html')


# Admin Dashboard
@user_passes_test(is_admin, login_url='custom_admin_login')
def admin_dashboard(request):

    # Calculate dashboard statistics.
    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    total_revenue = Order.objects.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    # Fetch the latest five orders.
    recent_orders = Order.objects.order_by('-created_at')[:5]

    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_customers': total_customers,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
    }

    return render(
        request,
        'dashboard/admin_dashboard.html',
        context
    )


# Admin Logout
@require_POST
def admin_logout(request):

    # End the current admin session.
    logout(request)

    return redirect('login')


# Product Management - Show all products
@user_passes_test(is_admin, login_url='custom_admin_login')
def product_list(request):

    # Fetch all products, newest first.
    products = Product.objects.all().order_by('-id')

    return render(request, 'dashboard/product_list.html', {
        'products': products
    })


# Add New Product
@user_passes_test(is_admin, login_url='custom_admin_login')
def add_product(request):

    if request.method == 'POST':

        # Get submitted form data, including uploaded image.
        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()

            messages.success(request, 'Product added successfully!')
            return redirect('product_list')

    else:
        # Display an empty form.
        form = ProductForm()

    return render(request, 'dashboard/product_form.html', {
        'form': form,
        'page_title': 'Add New Product'
    })


# Edit Existing Product
@user_passes_test(is_admin, login_url='custom_admin_login')
def edit_product(request, pk):

    # Find the selected product or show a 404 page.
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':

        # Bind submitted data to the existing product.
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            form.save()

            messages.success(request, 'Product updated successfully!')
            return redirect('product_list')

    else:
        # Show existing product details in the form.
        form = ProductForm(instance=product)

    return render(request, 'dashboard/product_form.html', {
        'form': form,
        'page_title': 'Edit Product'
    })


# Delete Product
@user_passes_test(is_admin, login_url='custom_admin_login')
@require_POST
def delete_product(request, pk):

    # Find the product and delete its database record.
    product = get_object_or_404(Product, pk=pk)
    product.delete()

    messages.success(request, 'Product deleted successfully!')

    return redirect('product_list')



# ---------------------------------
# ORDER MANAGEMENT
# ---------------------------------

# 1. Display all orders with search and filter.
@user_passes_test(is_admin, login_url='custom_admin_login')
def order_list(request):

    # Fetch latest orders first.
    orders = Order.objects.all().order_by('-created_at')

    # Search by customer name, email or order ID.
    search = request.GET.get('search', '').strip()

    if search:
        orders = orders.filter(
            Q(customer_name__icontains=search) |
            Q(email__icontains=search) |
            Q(id__icontains=search)
        )

    # Filter orders by status.
    selected_status = request.GET.get('status', '')

    if selected_status in dict(Order.STATUS_CHOICES):
        orders = orders.filter(status=selected_status)

    context = {
        'orders': orders,
        'search': search,
        'selected_status': selected_status,
        'status_choices': Order.STATUS_CHOICES,
    }

    return render(request, 'dashboard/order_list.html', context)


# 2. Display complete details of a selected order.
@user_passes_test(is_admin, login_url='custom_admin_login')
def order_detail(request, pk):

    # Fetch order and its related products.
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'),
        pk=pk
    )

    return render(request, 'dashboard/order_detail.html', {
        'order': order,
        'status_choices': Order.STATUS_CHOICES,
    })


# 3. Update order status.
@user_passes_test(is_admin, login_url='custom_admin_login')
@require_POST
def update_order_status(request, pk):

    # Find the selected order.
    order = get_object_or_404(Order, pk=pk)

    new_status = request.POST.get('status')

    # Check whether selected status is valid.
    if new_status in dict(Order.STATUS_CHOICES):

        order.status = new_status
        order.save(update_fields=['status'])

        messages.success(request, 'Order status updated successfully!')

    else:
        messages.error(request, 'Invalid order status.')

    return redirect('order_detail', pk=order.pk)



# ---------------------------------
# CUSTOMER MANAGEMENT
# ---------------------------------

# 1. Display all registered customers.
@user_passes_test(is_admin, login_url='custom_admin_login')
def customer_list(request):

    # Only show normal customer accounts.
    customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).order_by('-date_joined')

    # Search customers by name, username or email.
    search = request.GET.get('search', '').strip()

    if search:
        customers = customers.filter(
            Q(first_name__icontains=search) |
            Q(username__icontains=search) |
            Q(email__icontains=search)
        )

    return render(request, 'dashboard/customer_list.html', {
        'customers': customers,
        'search': search,
    })


# 2. Display one customer's details and orders.
@user_passes_test(is_admin, login_url='custom_admin_login')
def customer_detail(request, pk):

    customer = get_object_or_404(
        User,
        pk=pk,
        is_staff=False,
        is_superuser=False
    )

    # Fetch orders connected to this customer.
    customer_orders = Order.objects.filter(
        user=customer
    ).order_by('-created_at')

    return render(request, 'dashboard/customer_detail.html', {
        'customer': customer,
        'customer_orders': customer_orders,
    })

# Show all stitching bookings with search and status filter
@user_passes_test(is_admin, login_url='custom_admin_login')
def stitching_order_list(request):

    orders = StitchingOrder.objects.select_related(
        'customer'
    ).order_by('-created_at')

    # Search by customer name, username, email or booking ID
    search = request.GET.get('search', '').strip()

    if search:
        orders = orders.filter(
            Q(customer__username__icontains=search) |
            Q(customer__first_name__icontains=search) |
            Q(customer__email__icontains=search) |
            Q(id__icontains=search)
        )

    # Filter bookings by selected status
    selected_status = request.GET.get('status', '')

    if selected_status in dict(StitchingOrder.STATUS_CHOICES):
        orders = orders.filter(status=selected_status)

    context = {
        'orders': orders,
        'search': search,
        'selected_status': selected_status,
        'status_choices': StitchingOrder.STATUS_CHOICES,
    }

    return render(
        request,
        'dashboard/stitching_order_list.html',
        context
    )


# Show complete details of one stitching booking
@user_passes_test(is_admin, login_url='custom_admin_login')
def stitching_order_detail(request, pk):

    order = get_object_or_404(
        StitchingOrder.objects.select_related('customer'),
        pk=pk
    )

    # Measurement is optional, so handle bookings without measurements
    measurement = Measurement.objects.filter(order=order).first()

    context = {
        'order': order,
        'measurement': measurement,
        'status_choices': StitchingOrder.STATUS_CHOICES,
    }

    return render(
        request,
        'dashboard/stitching_order_detail.html',
        context
    )


# Update stitching booking status and delivery information
@user_passes_test(is_admin, login_url='custom_admin_login')
@require_POST
def update_stitching_status(request, pk):

    order = get_object_or_404(StitchingOrder, pk=pk)

    new_status = request.POST.get('status')
    delivery_boy = request.POST.get('delivery_boy', '').strip()
    stitching_charges = request.POST.get('stitching_charges', '').strip()

    # Validate status against the model choices
    if new_status not in dict(StitchingOrder.STATUS_CHOICES):
        messages.error(request, 'Invalid stitching status.')
        return redirect('stitching_order_detail', pk=order.pk)

    # Update booking information
    order.status = new_status
    order.delivery_boy = delivery_boy

    # Validate charges before saving
    if stitching_charges:
        try:
            charges = float(stitching_charges)

            if charges < 0:
                raise ValueError

            order.stitching_charges = charges

        except ValueError:
            messages.error(request, 'Please enter valid stitching charges.')
            return redirect('stitching_order_detail', pk=order.pk)

    order.save()

    messages.success(request, 'Stitching booking updated successfully!')

    return redirect('stitching_order_detail', pk=order.pk)


# CONTACT MESSAGE MANAGEMENT

# Display all customer contact messages
@user_passes_test(is_admin, login_url='custom_admin_login')
def contact_message_list(request):

    contact_messages = ContactMessage.objects.all().order_by('-created_at')

    search = request.GET.get('search', '').strip()

    if search:
        contact_messages = contact_messages.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(subject__icontains=search)
        )

    return render(request, 'dashboard/contact_message_list.html', {
        'contact_messages': contact_messages,
        'search': search,
    })


# Display one contact message
# @user_passes_test(is_admin, login_url='custom_admin_login')
# def contact_message_detail(request, pk):

#     contact_message = get_object_or_404(ContactMessage, pk=pk)

#     # Mark message as read when admin opens it
#     if not contact_message.is_read:
#         contact_message.is_read = True
#         contact_message.save(update_fields=['is_read'])

#     return render(request, 'dashboard/contact_message_detail.html', {
#         'contact_message': contact_message,
#     })

@user_passes_test(is_admin, login_url='custom_admin_login')
def contact_message_detail(request, pk):

    contact_message = get_object_or_404(ContactMessage, pk=pk)

    if not contact_message.is_read:
        contact_message.is_read = True
        contact_message.save(update_fields=['is_read'])

    return render(request, 'dashboard/contact_message_detail.html', {
        'contact_message': contact_message,
    })