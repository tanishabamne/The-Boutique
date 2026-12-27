
from django.shortcuts import render, get_object_or_404
from .models import Product


# Display homepage for all visitors
def home(request):
    products = Product.objects.all()

    return render(request, 'products/home.html', {
        'products': products
    })


# Display women's products
def women(request):
    products = Product.objects.filter(category__iexact='Women')

    return render(request, 'products/women.html', {
        'products': products
    })


# Display product details
def product_detail(request, pk):
    product = get_object_or_404(Product, id=pk)

    return render(request, 'products/product_detail.html', {
        'product': product
    })


# Display men's products
def men(request):
    products = Product.objects.filter(category__iexact='Men')

    return render(request, 'products/men.html', {
        'products': products
    })


# Display About Us page
def about(request):
    return render(request, 'products/about.html')


# Display Contact Us page
def contact(request):
    return render(request, 'products/contact.html')
