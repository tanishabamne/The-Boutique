
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST

# Only this exact email is allowed for the custom admin login.
ADMIN_EMAILS = {
    'admin@theboutique.com',
}


def register_view(request):

    # Show registration form when page is opened.
    if request.method == 'GET':
        return render(request, 'accounts/register.html')

    # Handle registration form submission.
    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # Validate required fields.
        if not all([name, username, email, password, confirm_password]):
            return render(request, 'accounts/register.html', {
                'error': 'Please fill all the fields.'
            })

        # Check password confirmation.
        if password != confirm_password:
            return render(request, 'accounts/register.html', {
                'error': 'Passwords do not match.'
            })

        # Check username uniqueness.
        if User.objects.filter(username=username).exists():
            return render(request, 'accounts/register.html', {
                'error': 'Username already exists.'
            })

        # Check email uniqueness.
        if User.objects.filter(email__iexact=email).exists():
            return render(request, 'accounts/register.html', {
                'error': 'Email already registered.'
            })

        # Reserve the admin email.
        if email in ADMIN_EMAILS:
            return render(request, 'accounts/register.html', {
                'error': 'This email is reserved.'
            })

        # Create the customer account securely.
        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=name,
            is_staff=False,
            is_superuser=False
        )

        # Redirect to login only after successful registration.
        return redirect('login')

def login_view(request):

    # Display login form whenever the login URL is opened.
    if request.method == 'GET':
        return render(request, 'accounts/login.html')

    if request.method == 'POST':

        login_value = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Find account by email or username.
        user_record = User.objects.filter(
            email__iexact=login_value
        ).first()

        if user_record is None:
            user_record = User.objects.filter(
                username__iexact=login_value
            ).first()

        user = None

        # Verify the entered password.
        if user_record:
            user = authenticate(
                request,
                username=user_record.username,
                password=password
            )

        if user is not None:

            # Authorized admin.
            if user.email.lower() in ADMIN_EMAILS and user.is_staff:
                login(request, user)
                return redirect('custom_dashboard')

            # Block unauthorized staff accounts.
            if user.is_staff:
                return render(request, 'accounts/login.html', {
                    'error': 'Admin account is not authorized.'
                })

            # Normal customer.
            login(request, user)
            return redirect('home')

        # Invalid credentials.
        return render(request, 'accounts/login.html', {
            'error': 'Invalid username/email or password.'
        })


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')
