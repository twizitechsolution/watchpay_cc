import uuid
from django.db import models
from django.contrib.auth.models import User


class PlatformConfig(models.Model):
    """
    Singleton model to hold RSPay Credentials and other platform-wide settings.
    """
    rspay_merchant_id = models.CharField(max_length=64, blank=True, null=True)
    rspay_secret_key = models.CharField(max_length=128, blank=True, null=True)
    rspay_base_url = models.CharField(max_length=256, default="https://api.rs-pay.cc")
    platform_name = models.CharField(max_length=100, default="PayNex")
    support_email = models.CharField(max_length=100, default="support@paynex.com")

    def __str__(self):
        return f"{self.platform_name} Platform Config"

    @classmethod
    def get_solo(cls):
        obj, created = cls.objects.get_or_create(id=1)
        return obj


class Merchant(models.Model):
    """
    Merchant account representing platform client companies.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='merchant_profile', blank=True, null=True)
    name = models.CharField(max_length=128)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    merchant_id = models.CharField(max_length=32, unique=True, blank=True)
    api_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    api_secret = models.CharField(max_length=64, unique=True, blank=True)
    
    wallet_balance = models.DecimalField(max_digits=18, decimal_places=2, default=0.00)
    pending_balance = models.DecimalField(max_digits=18, decimal_places=2, default=0.00)
    
    is_active = models.BooleanField(default=True)
    notify_url = models.URLField(max_length=256, blank=True, null=True)
    redirect_url = models.URLField(max_length=256, blank=True, null=True)
    ip_whitelist = models.TextField(blank=True, null=True, help_text="Comma-separated list of allowed IPs")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.merchant_id})"

    def save(self, *args, **kwargs):
        if not self.merchant_id:
            # Auto-generate unique merchant ID
            count = Merchant.objects.count()
            self.merchant_id = f"PAYNEX_M{count + 1:03d}"
            
        if not self.api_secret:
            # Auto-generate random 32-character hex API secret
            self.api_secret = uuid.uuid4().hex
            
        super().save(*args, **kwargs)


class DepositOrder(models.Model):
    """
    Deposit order representing customer pay-in transactions.
    """
    STATUS_CHOICES = (
        ('PENDING', 'PENDING'),
        ('SUCCESS', 'SUCCESS'),
        ('FAILED', 'FAILED'),
        ('PARTIAL', 'PARTIAL'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name='deposits')
    merchant_order_id = models.CharField(max_length=64, db_index=True)
    platform_order_id = models.CharField(max_length=64, unique=True, db_index=True)
    rspay_order_id = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    actual_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=10, default='INR')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    
    pay_url = models.TextField(blank=True, null=True)
    utr = models.CharField(max_length=32, blank=True, null=True, db_index=True)
    ext = models.CharField(max_length=256, blank=True, null=True)
    user_name = models.CharField(max_length=128)
    notify_url = models.URLField(max_length=256)
    is_test = models.BooleanField(default=False)
    
    rspay_callback_raw = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        # Prevent duplicate merchant_order_id per merchant
        unique_together = ('merchant', 'merchant_order_id')
        ordering = ['-created_at']

    def __str__(self):
        return f"Deposit {self.platform_order_id} - {self.status}"


class WithdrawalOrder(models.Model):
    """
    Withdrawal order representing merchant pay-out transactions.
    """
    STATUS_CHOICES = (
        ('PENDING', 'PENDING'),
        ('PROCESSING', 'PROCESSING'),
        ('SUCCESS', 'SUCCESS'),
        ('FAILED', 'FAILED'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name='withdrawals')
    merchant_order_id = models.CharField(max_length=64, db_index=True)
    platform_order_id = models.CharField(max_length=64, unique=True, db_index=True)
    rspay_order_id = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    
    account_name = models.CharField(max_length=128)
    account_number = models.CharField(max_length=64)
    ifsc_code = models.CharField(max_length=64)
    
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    fail_reason = models.TextField(blank=True, null=True)
    utr = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    ext = models.CharField(max_length=256, blank=True, null=True)
    
    rspay_callback_raw = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        # Prevent duplicate merchant_order_id per merchant
        unique_together = ('merchant', 'merchant_order_id')
        ordering = ['-created_at']

    def __str__(self):
        return f"Withdrawal {self.platform_order_id} - {self.status}"


class WebhookLog(models.Model):
    """
    Activity logs for tracking inbound and outbound webhook HTTP requests.
    """
    DIRECTION_CHOICES = (
        ('INBOUND', 'INBOUND'),
        ('OUTBOUND', 'OUTBOUND'),
    )
    ORDER_TYPE_CHOICES = (
        ('DEPOSIT', 'DEPOSIT'),
        ('WITHDRAWAL', 'WITHDRAWAL'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    direction = models.CharField(max_length=16, choices=DIRECTION_CHOICES)
    order_type = models.CharField(max_length=16, choices=ORDER_TYPE_CHOICES)
    payload = models.JSONField()
    response_sent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"WebhookLog {self.direction} - {self.order_type} ({self.created_at})"
