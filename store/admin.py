from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Product, Purchase, Return


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin interface for CustomUser"""
    fieldsets = UserAdmin.fieldsets + (
        ('Wallet', {'fields': ('wallet',)}),
    )
    list_display = ['username', 'email', 'wallet', 'is_staff']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin interface for Product"""
    list_display = ['name', 'price', 'quantity', 'created_at']
    list_filter = ['created_at', 'price']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Product Information', {
            'fields': ('name', 'description', 'price', 'image')
        }),
        ('Inventory', {
            'fields': ('quantity',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of products"""
        return False


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    """Admin interface for Purchase"""
    list_display = ['user', 'product', 'quantity', 'total_price', 'purchase_date']
    list_filter = ['purchase_date', 'user']
    search_fields = ['user__username', 'product__name']
    readonly_fields = ['user', 'product', 'quantity', 'total_price', 'purchase_date']

    def has_add_permission(self, request):
        """Prevent manual creation of purchases"""
        return False

    def has_delete_permission(self, request, obj=None):
        """Prevent manual deletion of purchases"""
        return False


@admin.register(Return)
class ReturnAdmin(admin.ModelAdmin):
    """Admin interface for Return requests"""
    list_display = ['purchase', 'request_date', 'status']
    list_filter = ['status', 'request_date']
    search_fields = ['purchase__user__username', 'purchase__product__name']
    readonly_fields = ['purchase', 'request_date']

    fields = ['purchase', 'request_date', 'status']

    def has_add_permission(self, request):
        """Prevent manual creation of returns"""
        return False

    def has_delete_permission(self, request, obj=None):
        """Only allow deletion through approve/reject logic"""
        return False
