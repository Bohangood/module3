from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # User views
    path('', views.home, name='home'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('purchases/', views.purchases, name='purchases'),
    path('purchase/<int:purchase_id>/return/', views.request_return, name='request_return'),
    
    # Admin views
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/products/', views.admin_products, name='admin_products'),
    path('admin/product/add/', views.admin_add_product, name='admin_add_product'),
    path('admin/product/<int:product_id>/edit/', views.admin_edit_product, name='admin_edit_product'),
    path('admin/returns/', views.admin_returns, name='admin_returns'),
    path('admin/return/<int:return_id>/approve/', views.admin_approve_return, name='admin_approve_return'),
    path('admin/return/<int:return_id>/reject/', views.admin_reject_return, name='admin_reject_return'),
]
