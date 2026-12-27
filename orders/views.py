
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model

from products.models import Product
from .models import Order, OrderItem
from stitching.models import StitchingOrder


# Add product to cart - login required
@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, id=pk)

    cart = request.session.get('cart', {})
    product_id = str(product.id)

    cart[product_id] = cart.get(product_id, 0) + 1

    request.session['cart'] = cart

    return redirect('cart')


# Display cart - public
def cart(request):
    cart_data = request.session.get('cart', {})

    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=int(product_id))

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'orders/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# Remove product - login required
@login_required
def remove_from_cart(request, pk):
    cart_data = request.session.get('cart', {})

    cart_data.pop(str(pk), None)
    request.session['cart'] = cart_data

    return redirect('cart')


# Update quantity - login required
@login_required
def update_cart(request, pk):
    if request.method == 'POST':
        cart_data = request.session.get('cart', {})
        product_id = str(pk)

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 1

        if product_id in cart_data and quantity >= 1:
            cart_data[product_id] = quantity
            request.session['cart'] = cart_data

    return redirect('cart')


# Checkout - login required
@login_required
def checkout(request):
    cart_data = request.session.get('cart', {})

    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=int(product_id))

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    if not cart_items:
        return redirect('cart')

    if request.method == 'POST':
        name = request.POST.get('customer_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if not all([name, email, phone, address]):
            error = 'Please fill in all the details.'

        elif not phone.isdigit() or len(phone) != 10:
            error = 'Please enter a valid 10-digit phone number.'

        else:
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    customer_name=name,
                    email=email,
                    phone=phone,
                    address=address,
                    total_amount=total
                )

                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item['product'],
                        price=item['product'].price,
                        quantity=item['quantity']
                    )

            request.session['cart'] = {}
            return redirect('order_confirmation', pk=order.id)

        return render(request, 'orders/checkout.html', {
            'cart_items': cart_items,
            'total': total,
            'error': error
        })

    return render(request, 'orders/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


# Order confirmation - login required
@login_required
def order_confirmation(request, pk):
    order = get_object_or_404(
        Order,
        id=pk,
        user=request.user
    )

    return render(request, 'orders/order_confirmation.html', {
        'order': order
    })


# Customer order history - login required
@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    stitching_orders = StitchingOrder.objects.filter(
        customer=request.user
    ).order_by('-created_at')

    return render(request, 'orders/my_orders.html', {
        'orders': orders,
        'stitching_orders': stitching_orders
    })


