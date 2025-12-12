from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.http import JsonResponse
from django.db import transaction
from django.utils import timezone
from django.core.paginator import Paginator
from decimal import Decimal

from .models import CustomUser, Product, Purchase, Return
from .forms import CustomUserCreationForm, ProductForm, PurchaseForm


# ==================== Authentication Views ====================

def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('store:home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! You have been given 10000 coins.')
            return redirect('store:home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'store/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('store:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('store:home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'store/login.html')


@login_required(login_url='store:login')
def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('store:home')


# ==================== User Views ====================

def home(request):
    """Home page with product list"""
    products = Product.objects.all()
    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    return render(request, 'store/home.html', {'products': products})


@login_required(login_url='store:login')
def product_detail(request, product_id):
    """Product detail view with purchase form"""
    product = get_object_or_404(Product, pk=product_id)
    
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']
            
            # Check stock
            if product.quantity < quantity:
                messages.error(request, f'Not enough stock! Only {product.quantity} items available.')
                return render(request, 'store/product_detail.html', {
                    'product': product,
                    'form': form
                })
            
            # Check wallet
            total_price = product.price * Decimal(quantity)
            if request.user.wallet < total_price:
                messages.error(request, f'Insufficient funds! You need {total_price}, but only have {request.user.wallet}.')
                return render(request, 'store/product_detail.html', {
                    'product': product,
                    'form': form
                })
            
            # Create purchase
            with transaction.atomic():
                purchase = Purchase.objects.create(
                    user=request.user,
                    product=product,
                    quantity=quantity,
                    total_price=total_price
                )
                
                # Deduct from product stock
                product.quantity -= quantity
                product.save()
                
                # Deduct from user wallet
                request.user.wallet -= total_price
                request.user.save()
                
            messages.success(request, f'Purchase successful! You bought {quantity} x {product.name}')
            return redirect('store:purchases')
    else:
        form = PurchaseForm()
    
    return render(request, 'store/product_detail.html', {
        'product': product,
        'form': form
    })


@login_required(login_url='store:login')
def purchases(request):
    """User's purchases view"""
    purchases = request.user.purchases.all()
    
    return render(request, 'store/purchases.html', {
        'purchases': purchases
    })


@login_required(login_url='store:login')
@require_http_methods(["POST"])
def request_return(request, purchase_id):
    """Request a return for a purchase"""
    purchase = get_object_or_404(Purchase, pk=purchase_id, user=request.user)
    
    # Check if return is possible
    if not purchase.can_return():
        messages.error(request, 'This item can no longer be returned (3 minutes have passed since purchase).')
        return redirect('store:purchases')
    
    # Check if return already requested
    if hasattr(purchase, 'return_request'):
        messages.warning(request, 'Return request already exists for this purchase.')
        return redirect('store:purchases')
    
    # Create return request
    Return.objects.create(purchase=purchase)
    messages.success(request, 'Return request submitted. Please wait for admin approval.')
    
    return redirect('store:purchases')


# ==================== Admin Views ====================

@staff_member_required
def admin_products(request):
    """Admin: View all products"""
    products = Product.objects.all()
    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    return render(request, 'store/admin/products.html', {'products': products})


@staff_member_required
def admin_add_product(request):
    """Admin: Add new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('store:admin_products')
    else:
        form = ProductForm()
    
    return render(request, 'store/admin/product_form.html', {
        'form': form,
        'title': 'Add Product'
    })


@staff_member_required
def admin_edit_product(request, product_id):
    """Admin: Edit product"""
    product = get_object_or_404(Product, pk=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('store:admin_products')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'store/admin/product_form.html', {
        'form': form,
        'title': 'Edit Product',
        'product': product
    })


@staff_member_required
def admin_returns(request):
    """Admin: View return requests"""
    returns = Return.objects.filter(status='pending')
    approved_returns = Return.objects.filter(status='approved')
    rejected_returns = Return.objects.filter(status='rejected')
    
    return render(request, 'store/admin/returns.html', {
        'pending_returns': returns,
        'approved_returns': approved_returns,
        'rejected_returns': rejected_returns
    })


@staff_member_required
@require_http_methods(["POST"])
def admin_approve_return(request, return_id):
    """Admin: Approve return request"""
    return_obj = get_object_or_404(Return, pk=return_id)
    purchase = return_obj.purchase
    
    with transaction.atomic():
        # Delete purchase
        purchase.delete()
        
        # Return quantity to product
        product = purchase.product
        product.quantity += purchase.quantity
        product.save()
        
        # Refund to user
        user = purchase.user
        user.wallet += purchase.total_price
        user.save()
        
        # Mark return as approved
        return_obj.status = 'approved'
        return_obj.save()
    
    messages.success(request, f'Return approved. User {purchase.user.username} has been refunded.')
    return redirect('store:admin_returns')


@staff_member_required
@require_http_methods(["POST"])
def admin_reject_return(request, return_id):
    """Admin: Reject return request"""
    return_obj = get_object_or_404(Return, pk=return_id)
    
    return_obj.status = 'rejected'
    return_obj.save()
    
    messages.warning(request, f'Return request rejected.')
    return redirect('store:admin_returns')


@staff_member_required
def admin_dashboard(request):
    """Admin dashboard"""
    total_products = Product.objects.count()
    total_purchases = Purchase.objects.count()
    pending_returns = Return.objects.filter(status='pending').count()
    total_users = CustomUser.objects.filter(is_staff=False).count()
    
    context = {
        'total_products': total_products,
        'total_purchases': total_purchases,
        'pending_returns': pending_returns,
        'total_users': total_users
    }
    
    return render(request, 'store/admin/dashboard.html', context)
