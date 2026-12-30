
from django.shortcuts import render, get_object_or_404 ,redirect
from .models import Product,ContactMessage
from django.contrib import messages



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
# def contact(request):
#     return render(request, 'products/contact.html')



# Display Contact Us page and save customer messages
# def contact(request):

#     if request.method == 'POST':

#         name = request.POST.get('name')
#         email = request.POST.get('email')
#         subject = request.POST.get('subject')
#         phone = request.POST.get('phone')
#         message = request.POST.get('message')

#         if name and email and subject and message:

#             ContactMessage.objects.create(
#                 name=name,
#                 email=email,
#                 subject=subject,
#                 phone=phone,
#                 message=message
#             )
#             return redirect('contact')
#     return render(request, 'products/contact.html')

def contact(request):

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        phone = request.POST.get('phone', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and subject and message:

            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                phone=phone,
                message=message
            )

            messages.success(
                request,
                'Your message has been sent successfully!'
            )

            return redirect('contact')

        messages.error(request, 'Please fill all required fields.')

    return render(request, 'products/contact.html')


