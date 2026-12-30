from django.urls import path
from . import views

urlpatterns = [

    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    path('browse/', views.browse_resources_view, name='browse_resources'),
    path('upload/', views.upload_resource_view, name='upload_resource'),
    path('my-listings/', views.my_listings_view, name='my_listings'),

    path('edit/<int:resource_id>/', views.edit_resource_view, name='edit_resource'),
    path('delete/<int:resource_id>/', views.delete_resource_view, name='delete_resource'),

    path('request/<int:resource_id>/', views.request_resource_view, name='request_resource'),

    path('incoming-requests/', views.incoming_requests_view, name='incoming_requests'),
    path('update-request/<int:request_id>/', views.update_request_view, name='update_request'),

    path('purchase-history/', views.purchase_history_view, name='purchase_history'),
    path('student-profile/', views.student_profile_view, name='student_profile'),

    path('orders/', views.orders_view, name='orders'),
    path('order/<int:order_id>/', views.order_detail_view, name='order_detail'),

    path('payment/<int:order_id>/', views.payment_view, name='payment'),
    path('process-payment/<int:order_id>/', views.process_payment_view, name='process_payment'),

]