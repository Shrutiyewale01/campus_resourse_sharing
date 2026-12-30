from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Resource, PurchaseRequest
from .forms import ResourceForm

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')


@login_required
def dashboard_view(request):
    return render(request, 'accounts/dashboard.html')


def logout_view(request):
    logout(request)
    return redirect('login')

def home_view(request):
    return render(request, 'accounts/home.html')
@login_required
def browse_resources_view(request):
    resources = Resource.objects.filter(status='Available')

    return render(request, 'accounts/browse_resources.html', {
        'resources': resources
    })

@login_required
def upload_resource_view(request):

    if request.method == 'POST':
        form = ResourceForm(request.POST)

        if form.is_valid():
            resource = form.save(commit=False)
            resource.owner = request.user
            resource.save()

            return redirect('browse_resources')

    else:
        form = ResourceForm()

    return render(request, 'accounts/upload_resource.html', {
        'form': form
    })

@login_required
def my_listings_view(request):
    resources = Resource.objects.filter(owner=request.user)

    return render(request, 'accounts/my_listings.html', {
        'resources': resources
    })

@login_required
def edit_resource_view(request, resource_id):
    resource = get_object_or_404(
        Resource,
        id=resource_id,
        owner=request.user
    )

    if request.method == 'POST':
        form = ResourceForm(request.POST, instance=resource)
        if form.is_valid():
            form.save()
            return redirect('my_listings')
    else:
        form = ResourceForm(instance=resource)

    return render(request, 'accounts/edit_resource.html', {
        'form': form
    })

@login_required
def delete_resource_view(request, resource_id):
    resource = get_object_or_404(
        Resource,
        id=resource_id,
        owner=request.user
    )

    if request.method == 'POST':
        resource.delete()
        return redirect('my_listings')

    return redirect('my_listings')

@login_required
def request_resource_view(request, resource_id):
    resource = get_object_or_404(
        Resource,
        id=resource_id,
        status='Available'
    )

    if request.method == 'POST':

        if resource.owner == request.user:
            messages.error(request, "You cannot request your own resource.")
            return redirect('browse_resources')

        existing_request = PurchaseRequest.objects.filter(
            resource=resource,
            requester=request.user
        ).exists()

        if existing_request:
            messages.info(request, "You have already requested this resource.")
        else:
            PurchaseRequest.objects.create(
                resource=resource,
                requester=request.user
            )
            messages.success(request, "Purchase request sent successfully!")

    return redirect('browse_resources')