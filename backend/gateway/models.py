import uuid
from django.db import models
from django.contrib.auth.models import User


class PlatformConfig(models.Model):
    """
    Singleton model to hold WatchPay Credentials and other platform-wide settings.
    Zero hardcoded merchant credentials — everything is configurable via Admin Panel.
    """
    # Legacy RSPay columns (kept for migration compatibility, no longer used)
    rspay_merchant_id = models.CharField(max_length=64, blank=True, null=True)
    rspay_secret_key = models.CharField(max_length=128, blank=True, null=True)
    rspay_base_url = models.CharField(max_length=256, default="https://api.rs-pay.cc")

    # WatchPay (Wataiglobal) Configuration
    watchpay_enabled = models.BooleanField(default=True)
    watchpay_base_url = models.CharField(max_length=256, default="https://api.wataiglobal.com")
    watchpay_mch_id = models.CharField(max_length=64, blank=True, null=True)
    watchpay_payin_key = models.CharField(max_length=128, blank=True, null=True)
    watchpay_payout_key = models.CharField(max_length=128, blank=True, null=True)
    watchpay_pay_type = models.CharField(max_length=16, default="101")
    watchpay_bank_code = models.CharField(max_length=32, default="IDPT0001", blank=True)
    site_base_url = models.CharField(max_length=256, blank=True, null=True, help_text="Optional HTTPS base URL override for notify_url & page_url")
    deposit_expiry_minutes = models.IntegerField(default=60)

    platform_name = models.CharField(max_length=100, default="WatchPay")
    support_email = models.CharField(max_length=100, default="support@watchpay.com")

    def __str__(self):
        return f"{self.platform_name} Platform Config"

    def save(self, *args, **kwargs):
        if self.watchpay_base_url:
            self.watchpay_base_url = self.watchpay_base_url.strip().rstrip('/')
        if self.site_base_url:
            self.site_base_url = self.site_base_url.strip().rstrip('/')
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, created = cls.objects.get_or_create(id=1)
        return obj


class Merchant(models.Model):
    """
    Sub-merchant client details and system balances.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="merchant_profile")
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    merchant_id = models.CharField(max_length=32, unique=True, blank=True)
    api_key = models.UUIDField(default=uuid.uuid4, unique=True)
    api_secret = models.CharField(max_length=128, blank=True)
    
    wallet_balance = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000)
    pending_balance = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000)
    
    is_active = models.BooleanField(default=True)
    is_red_flagged = models.BooleanField(default=False, help_text="When enabled, withdrawals from this merchant are held for manual Admin PROCEED approval")
    notify_url = models.URLField(max_length=500, blank=True, null=True)
    redirect_url = models.URLField(max_length=500, blank=True, null=True)
    ip_whitelist = models.TextField(blank=True, null=True, help_text="Comma separated list of IPs")
    
    deposit_fee_percent = models.DecimalField(max_digits=5, decimal_places=2, default=7.50)
    withdrawal_fee_percent = models.DecimalField(max_digits=5, decimal_places=2, default=7.50)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.merchant_id})"

    def save(self, *args, **kwargs):
        if not self.merchant_id:
            # Auto-generate unique merchant ID
            count = Merchant.objects.count()
            self.merchant_id = f"WATCHPAY_M{count + 1:03d}"
            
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
    gateway = models.CharField(max_length=32, default='watchpay')
    gateway_order_no = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    rspay_order_id = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    actual_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=10, default='INR')
    fee_charged = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000)
    net_amount = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    
    pay_url = models.TextField(blank=True, null=True)
    utr = models.CharField(max_length=32, blank=True, null=True, db_index=True)
    ext = models.CharField(max_length=256, blank=True, null=True)
    user_name = models.CharField(max_length=128)
    notify_url = models.URLField(max_length=256)
    admin_note = models.TextField(blank=True, null=True)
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
    gateway = models.CharField(max_length=32, default='watchpay')
    gateway_order_no = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    rspay_order_id = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    fee_charged = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000)
    net_amount = models.DecimalField(max_digits=18, decimal_places=4, default=0.0000)
    
    account_name = models.CharField(max_length=128)
    account_number = models.CharField(max_length=64)
    ifsc_code = models.CharField(max_length=64)
    bank_code = models.CharField(max_length=32, blank=True, null=True)
    notify_url = models.URLField(max_length=500, blank=True, null=True)
    
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    fail_reason = models.TextField(blank=True, null=True)
    admin_note = models.TextField(blank=True, null=True)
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


class UserSecurity(models.Model):
    """
    Holds TOTP 2FA configuration, encryption status, and password management states for users.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='security')
    
    two_factor_secret = models.CharField(max_length=255, blank=True, null=True, help_text="Encrypted Base32 TOTP secret")
    two_factor_enabled = models.BooleanField(default=False)
    two_factor_confirmed_at = models.DateTimeField(blank=True, null=True)
    force_two_factor_setup = models.BooleanField(default=True)
    
    must_change_password = models.BooleanField(default=False)
    password_changed_at = models.DateTimeField(blank=True, null=True)
    last_two_factor_verified_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"UserSecurity ({self.user.username})"


class SecurityAuditLog(models.Model):
    """
    Stores system audit logs for critical security actions.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='security_audit_logs')
    action = models.CharField(max_length=64, db_index=True)
    ip_address = models.CharField(max_length=45, blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    details = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} - {self.user.username if self.user else 'Anonymous'} ({self.created_at})"


class MerchantBalanceLog(models.Model):
    """
    Audit log for every manual wallet balance adjustment (CREDIT / DEBIT) made by Admin.
    """
    ACTION_CHOICES = (
        ('CREDIT', 'CREDIT'),
        ('DEBIT', 'DEBIT'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    merchant = models.ForeignKey(Merchant, on_delete=models.CASCADE, related_name='balance_logs')
    admin_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='merchant_balance_adjustments')
    action = models.CharField(max_length=16, choices=ACTION_CHOICES)
    amount = models.DecimalField(max_digits=18, decimal_places=4)
    balance_before = models.DecimalField(max_digits=18, decimal_places=4)
    balance_after = models.DecimalField(max_digits=18, decimal_places=4)
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.merchant.merchant_id} {self.action} {self.amount} ({self.created_at})"

