from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.utils import timezone
from datetime import timedelta


class CustomUser(AbstractUser):
    """Extended User model with wallet field"""
    wallet = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=10000,
        validators=[MinValueValidator(0)],
        help_text="User's wallet balance"
    )

    def __str__(self):
        return f"{self.username} (wallet: {self.wallet})"


class Product(models.Model):
    """Product model for the online store"""
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Quantity in stock"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (Stock: {self.quantity})"

    class Meta:
        ordering = ['-created_at']


class Purchase(models.Model):
    """Purchase model for tracking user purchases"""
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='purchases'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='purchases'
    )
    quantity = models.IntegerField(
        validators=[MinValueValidator(1)]
    )
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    purchase_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.quantity}x)"

    def can_return(self):
        """Check if purchase can be returned (within 3 minutes)"""
        return timezone.now() - self.purchase_date < timedelta(minutes=3)

    class Meta:
        ordering = ['-purchase_date']


class Return(models.Model):
    """Return request model"""
    purchase = models.OneToOneField(
        Purchase,
        on_delete=models.CASCADE,
        related_name='return_request'
    )
    request_date = models.DateTimeField(auto_now_add=True)

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    def __str__(self):
        return f"Return for {self.purchase} - {self.status}"

    class Meta:
        ordering = ['-request_date']
