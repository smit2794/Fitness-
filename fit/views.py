from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages


# SIGNUP
def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # check email
        if not email.endswith('@gmail.com'):
            return render(request, 'signup.html', {'error': 'Please use Gmail only (example@gmail.com)'})

        # check if already exist
        if User.objects.filter(Q(username=username) | Q(email=email)).exists():
            return render(request, 'signup.html', {'error': 'Username or email already exists'})

        # create new user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        return redirect('login')

    return render(request, 'signup.html')


# LOGIN
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # admin login
        if email == 'admin@gmail.com' and password == 'admin@123':
            admin_user, created = User.objects.get_or_create(
                username='admin',
                defaults={'email': 'admin@gmail.com', 'is_staff': True, 'is_superuser': True}
            )
            if created:
                admin_user.set_password('admin@123')
                admin_user.save()
            login(request, admin_user)
            return redirect('admin_dashboard')

        # user login
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            return render(request, 'login.html', {'error': 'Invalid email or password'})

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {'error': 'Invalid email or password'})

    return render(request, 'login.html')


# LOGOUT
def logout_view(request):
    logout(request)
    return redirect('login')


# HOME
#@login_required
def home_view(request):
    return render(request, 'home.html')

# ADMIN CHECK
def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.email == 'admin@gmail.com')


# ADMIN DASHBOARD
#@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


# ADMIN USER INFO
#@user_passes_test(is_admin)
def admin_userinfo(request):
    users = User.objects.exclude(email='admin@gmail.com')
    return render(request, 'admin_userinfo.html', {'users': users})


#  ADMIN PANEL (OLD REDIRECT)
#@user_passes_test(is_admin)
def admin_panel(request):
    return redirect('admin_dashboard')


#  DELETE USER 
#@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = User.objects.get(id=user_id)
    if user.email != 'admin@gmail.com':
        user.delete()
        messages.success(request, "User deleted successfully.")
    return redirect('admin_userinfo')


# EDIT USER
#@user_passes_test(is_admin)
def edit_user(request, user_id):
    user = User.objects.get(id=user_id)
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.save()
        messages.success(request, "User updated successfully.")
        return redirect('admin_userinfo')
    return render(request, 'edit_user.html', {'user': user})
