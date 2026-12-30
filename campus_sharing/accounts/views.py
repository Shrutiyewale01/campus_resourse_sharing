from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Resource, PurchaseRequest, Order, Payment
from  django.db import transaction
from  django.db.models import Q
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
            messages.error(
                request,
                "You cannot request your own resource."
            )
            return redirect('browse_resources')

        existing_request = PurchaseRequest.objects.filter(
            resource=resource,
            requester=request.user,
            status__in=['Pending', 'Accepted']
        ).exists()

        if existing_request:
            messages.info(
                request,
                "You already have an active request for this resource."
            )
        else:
            PurchaseRequest.objects.create(
                resource=resource,
                requester=request.user
            )

            messages.success(
                request,
                "Purchase request sent successfully!"
            )

    return redirect('browse_resources')
@login_required
def incoming_requests_view(request):
    incoming_requests = PurchaseRequest.objects.filter(
        resource__owner=request.user
    ).select_related('resource', 'requester')

    return render(
        request,
        'accounts/incoming_requests.html',
        {'incoming_requests': incoming_requests}
    )
@login_required
def update_request_view(request, request_id):

    purchase_request = get_object_or_404(
        PurchaseRequest,
        id=request_id,
        resource__owner=request.user
    )

    if request.method == 'POST':

        action = request.POST.get('action')

        if purchase_request.status != 'Pending':
            messages.info(
                request,
                "This request has already been processed."
            )

        elif action == 'accept':

            resource = purchase_request.resource

            if resource.status == 'Sold':
                messages.error(
                    request,
                    "This resource has already been sold."
                )

            elif PurchaseRequest.objects.filter(
                resource=resource,
                status='Accepted'
            ).exclude(id=purchase_request.id).exists():

                messages.error(
                    request,
                    "Another request is already accepted."
                )

            else:
                order, created = Order.objects.get_or_create(
                    purchase_request=purchase_request,
                    defaults={
                        'total_amount': resource.price,
                        'balance_amount': resource.price,
                        'order_status': 'Pending Payment'
                    }
                )

                purchase_request.status = 'Accepted'
                purchase_request.save()

                messages.success(
                    request,
                    "Request accepted! Order created successfully."
                )

        elif action == 'reject':

            purchase_request.status = 'Rejected'
            purchase_request.save()

            messages.success(
                request,
                "Purchase request rejected!"
            )

    return redirect('incoming_requests')
@login_required
def purchase_history_view(request):

    sent_requests = PurchaseRequest.objects.filter(
        requester=request.user
    ).select_related(
        'resource',
        'resource__owner'
    ).order_by('-created_at')

    received_requests = PurchaseRequest.objects.filter(
        resource__owner=request.user
    ).select_related(
        'resource',
        'requester'
    ).order_by('-created_at')

    return render(
        request,
        'accounts/purchase_history.html',
        {
            'sent_requests': sent_requests,
            'received_requests': received_requests
        }
    )
@login_required
def student_profile_view(request):

    if request.method == 'POST':

        request.user.first_name = request.POST.get(
            'first_name', ''
        ).strip()

        request.user.last_name = request.POST.get(
            'last_name', ''
        ).strip()

        request.user.email = request.POST.get(
            'email', ''
        ).strip()

        request.user.save()

        messages.success(
            request,
            "Your profile has been updated successfully!"
        )

        return redirect('student_profile')

    return render(
        request,
        'accounts/student_profile.html',
        {'student': request.user}
    )
@login_required
def orders_view(request):

    orders = Order.objects.filter(
        Q(purchase_request__requester=request.user) |
        Q(purchase_request__resource__owner=request.user)
    ).select_related(
        'purchase_request__resource',
        'purchase_request__requester',
        'purchase_request__resource__owner'
    ).order_by('-order_date')

    return render(
        request,
        'accounts/orders.html',
        {'orders': orders}
    )


@login_required
def order_detail_view(request, order_id):

    order = get_object_or_404(
        Order.objects.filter(
            Q(purchase_request__requester=request.user) |
            Q(purchase_request__resource__owner=request.user)
        ).select_related(
            'purchase_request__resource',
            'purchase_request__requester',
            'purchase_request__resource__owner'
        ),
        id=order_id
    )

    return render(
        request,
        'accounts/order_detail.html',
        {'order': order}
    )
@login_required
def payment_view(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        purchase_request__requester=request.user
    )

    if order.order_status == 'Paid':
        messages.info(request, "This order is already paid.")
        return redirect('order_detail', order_id=order.id)

    if order.purchase_request.status != 'Accepted':
        messages.error(request, "This order is not approved for payment.")
        return redirect('order_detail', order_id=order.id)

    if order.purchase_request.resource.status == 'Sold':
        messages.error(request, "This resource is already sold.")
        return redirect('order_detail', order_id=order.id)

    return render(request, 'accounts/payment.html', {'order': order})


@login_required
def process_payment_view(request, order_id):

    if request.method != 'POST':
        return redirect('order_detail', order_id=order_id)

    with transaction.atomic():

        order = get_object_or_404(
            Order.objects.select_for_update(),
            id=order_id,
            purchase_request__requester=request.user
        )

        resource = Resource.objects.select_for_update().get(
            id=order.purchase_request.resource_id
        )

        if order.order_status == 'Paid':
            messages.info(request, "This order is already paid.")
            return redirect('order_detail', order_id=order.id)

        if order.purchase_request.status != 'Accepted':
            messages.error(request, "This order is not approved for payment.")
            return redirect('order_detail', order_id=order.id)

        if resource.status == 'Sold':
            messages.error(request, "This resource is already sold.")
            return redirect('order_detail', order_id=order.id)

        result = request.POST.get('payment_result')

        if result not in ['Success', 'Failed']:
            messages.error(request, "Invalid payment selection.")
            return redirect('payment', order_id=order.id)

        Payment.objects.create(
            order=order,
            amount=order.balance_amount,
            payment_type='Demo Payment',
            payment_status=result
        )

        if result == 'Success':

            order.order_status = 'Paid'
            order.balance_amount = 0
            order.save()

            resource.status = 'Sold'
            resource.save()

            PurchaseRequest.objects.filter(
                resource=resource,
                status='Pending'
            ).update(status='Rejected')

            messages.success(
                request,
                "Payment successful! Your order is confirmed."
            )

        else:

            order.order_status = 'Pending Payment'
            order.save()

            messages.error(
                request,
                "Payment failed. You can try again."
            )

    return redirect('order_detail', order_id=order.id)