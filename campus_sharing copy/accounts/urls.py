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
    path('edit/<int:resource_id>/',views.edit_resource_view, name='edit_resource'),
    path('delete/<int:resource_id>/', views.delete_resource_view, name='delete_resource'),
    path('request/<int:resource_id>/', views.request_resource_view, name='request_resource'),
]