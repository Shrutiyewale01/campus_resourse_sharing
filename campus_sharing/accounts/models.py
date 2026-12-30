from django.db import models
from django.contrib.auth.models import User
import uuid


class Resource(models.Model):

    CATEGORY_CHOICES = [
        ('Books', 'Books'),
        ('Notes', 'Notes'),
        ('Study Materials', 'Study Materials'),
        ('Equipment', 'Equipment'),
    ]

    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Sold', 'Sold'),
    ]

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='resources'
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Available'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class PurchaseRequest(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]

    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        related_name='purchase_requests'
    )

    requester = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='purchase_requests'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.requester.username} - {self.resource.title}"


class Order(models.Model):

    STATUS_CHOICES = [
        ('Pending Payment', 'Pending Payment'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
    ]

    purchase_request = models.OneToOneField(
        PurchaseRequest,
        on_delete=models.CASCADE,
        related_name='order'
    )

    order_date = models.DateTimeField(auto_now_add=True)

    total_amount = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    balance_amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    order_status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='Pending Payment'
    )

    def __str__(self):
        return f"Order #{self.id} - {self.order_status}"
    
    import uuid


class Payment(models.Model):

    STATUS_CHOICES = [
        ('Success', 'Success'),
        ('Failed', 'Failed'),
    ]

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    payment_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    payment_type = models.CharField(
        max_length=30,
        default='Demo Payment'
    )

    transaction_reference = models.CharField(
        max_length=100,
        unique=True,
        blank=True
    )

    payment_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):

        if not self.transaction_reference:
            self.transaction_reference = (
                "DEMO-" + uuid.uuid4().hex[:12].upper()
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.transaction_reference