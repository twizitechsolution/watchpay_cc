from django.contrib import admin
from .models import PlatformConfig, Merchant, DepositOrder, WithdrawalOrder, WebhookLog


@admin.register(PlatformConfig)
class PlatformConfigAdmin(admin.ModelAdmin):
    list_display = ('platform_name', 'rspay_merchant_id', 'rspay_base_url', 'support_email')
    
    def has_add_permission(self, request):
        # Prevent creating multiple config objects
        return not PlatformConfig.objects.exists()


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ('name', 'merchant_id', 'email', 'wallet_balance', 'pending_balance', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'merchant_id', 'email')
    readonly_fields = ('merchant_id', 'api_key', 'api_secret')


@admin.register(DepositOrder)
class DepositOrderAdmin(admin.ModelAdmin):
    list_display = ('platform_order_id', 'merchant', 'merchant_order_id', 'amount', 'actual_amount', 'status', 'utr', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('platform_order_id', 'merchant_order_id', 'utr', 'merchant__name')
    readonly_fields = ('platform_order_id',)


@admin.register(WithdrawalOrder)
class WithdrawalOrderAdmin(admin.ModelAdmin):
    list_display = ('platform_order_id', 'merchant', 'merchant_order_id', 'amount', 'status', 'utr', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('platform_order_id', 'merchant_order_id', 'utr', 'merchant__name')
    readonly_fields = ('platform_order_id',)


@admin.register(WebhookLog)
class WebhookLogAdmin(admin.ModelAdmin):
    list_display = ('direction', 'order_type', 'created_at')
    list_filter = ('direction', 'order_type', 'created_at')
    readonly_fields = ('direction', 'order_type', 'payload', 'response_sent', 'created_at')
