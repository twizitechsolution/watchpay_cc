from django.contrib import admin
from .models import PlatformConfig, Merchant, DepositOrder, WithdrawalOrder, WebhookLog, MerchantBalanceLog


@admin.register(PlatformConfig)
class PlatformConfigAdmin(admin.ModelAdmin):
    list_display = ('platform_name', 'watchpay_enabled', 'watchpay_mch_id', 'watchpay_base_url', 'watchpay_pay_type', 'deposit_expiry_minutes')
    
    def has_add_permission(self, request):
        # Prevent creating multiple config objects
        return not PlatformConfig.objects.exists()


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ('name', 'merchant_id', 'email', 'wallet_balance', 'pending_balance', 'is_active', 'is_red_flagged', 'created_at')
    list_filter = ('is_active', 'is_red_flagged', 'created_at')
    search_fields = ('name', 'merchant_id', 'email')
    readonly_fields = ('merchant_id', 'api_key', 'api_secret')


@admin.register(DepositOrder)
class DepositOrderAdmin(admin.ModelAdmin):
    list_display = ('platform_order_id', 'merchant', 'merchant_order_id', 'gateway', 'amount', 'actual_amount', 'status', 'utr', 'created_at')
    list_filter = ('status', 'gateway', 'created_at')
    search_fields = ('platform_order_id', 'merchant_order_id', 'gateway_order_no', 'utr', 'merchant__name')
    readonly_fields = ('platform_order_id', 'status', 'actual_amount', 'fee_charged', 'net_amount', 'gateway_order_no', 'admin_note', 'rspay_callback_raw', 'completed_at')


@admin.register(WithdrawalOrder)
class WithdrawalOrderAdmin(admin.ModelAdmin):
    list_display = ('platform_order_id', 'merchant', 'merchant_order_id', 'gateway', 'amount', 'status', 'utr', 'created_at')
    list_filter = ('status', 'gateway', 'created_at')
    search_fields = ('platform_order_id', 'merchant_order_id', 'gateway_order_no', 'utr', 'merchant__name')
    readonly_fields = ('platform_order_id', 'gateway_order_no', 'admin_note', 'rspay_callback_raw', 'completed_at')


@admin.register(WebhookLog)
class WebhookLogAdmin(admin.ModelAdmin):
    list_display = ('direction', 'order_type', 'created_at')
    list_filter = ('direction', 'order_type', 'created_at')
    readonly_fields = ('direction', 'order_type', 'payload', 'response_sent', 'created_at')


@admin.register(MerchantBalanceLog)
class MerchantBalanceLogAdmin(admin.ModelAdmin):
    list_display = ('merchant', 'action', 'amount', 'balance_before', 'balance_after', 'admin_user', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('merchant__name', 'merchant__merchant_id', 'note')
    readonly_fields = ('merchant', 'admin_user', 'action', 'amount', 'balance_before', 'balance_after', 'note', 'created_at')
