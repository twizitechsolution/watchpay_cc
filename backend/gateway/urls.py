from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PublicDepositCreateView, PublicPayoutCreateView,
    PublicDepositQueryView, PublicPayoutQueryView,
    PublicDepositBindUtrView,
    rspay_deposit_webhook, rspay_payout_webhook,
    MerchantLoginView, MerchantDashboardSummaryView,
    MerchantDepositListView, MerchantWithdrawalListView,
    MerchantWithdrawalRequestView, MerchantCredentialsView,
    MerchantCredentialsRegenerateView, MerchantTestDepositView,
    MerchantDepositStatusView,
    AdminDashboardStatsView, MerchantViewSet,
    AdminDepositsListView, AdminWithdrawalsListView, AdminProceedWithdrawalView,
    AdminRSPayBalanceView, AdminRSPayTestConnectionView, PlatformConfigView,
    AdminRSPayCheckUtrView, AdminRSPayReceiptView,
    mock_rspay_create_deposit, mock_rspay_create_payout,
    mock_rspay_balance, mock_cashier_page, cashier_error_page,
    mock_rspay_query_deposit, mock_rspay_query_payout,
    mock_rspay_bind_utr, mock_rspay_check_utr, mock_rspay_receipt,
    Merchant2FASetupInitView, Merchant2FASetupVerifyView,
    Merchant2FAVerifyView, MerchantPasswordChangeView,
    AdminReset2FAView, AdminResetPasswordView
)
from .watchpay_views import (
    watchpay_notify_webhook,
    watchpay_payout_notify_webhook,
    watchpay_pay_return_page,
    mock_watchpay_create_payin,
    mock_watchpay_query_payin,
    mock_watchpay_create_payout,
    mock_watchpay_query_payout,
    mock_watchpay_balance,
    mock_watchpay_cashier_page,
)

router = DefaultRouter()
router.register(r'admin-api/merchants', MerchantViewSet, basename='merchant-crud')

urlpatterns = [
    # 1. Public Merchant APIs
    path('api/v1/pay/create', PublicDepositCreateView.as_view(), name='api-pay-create'),
    path('api/v1/payout/create', PublicPayoutCreateView.as_view(), name='api-payout-create'),
    path('api/v1/pay/query', PublicDepositQueryView.as_view(), name='api-pay-query'),
    path('api/v1/payout/query', PublicPayoutQueryView.as_view(), name='api-payout-query'),
    path('api/v1/pay/bind-utr', PublicDepositBindUtrView.as_view(), name='api-pay-bind-utr'),

    # 2. Upstream WatchPay Webhooks & Return Page
    path('api/watchpay_notify.php', watchpay_notify_webhook, name='watchpay-notify-php'),
    path('api/watchpay_payout_notify.php', watchpay_payout_notify_webhook, name='watchpay-payout-notify-php'),
    path('webhook/watchpay/deposit/', watchpay_notify_webhook, name='webhook-watchpay-deposit'),
    path('webhook/watchpay/payout/', watchpay_payout_notify_webhook, name='webhook-watchpay-payout'),
    path('pay_return.php', watchpay_pay_return_page, name='watchpay-pay-return'),

    # Legacy RSPay Webhooks
    path('webhook/rspay/deposit/', rspay_deposit_webhook, name='webhook-rspay-deposit'),
    path('webhook/rspay/payout/', rspay_payout_webhook, name='webhook-rspay-payout'),

    # 3. Merchant Dashboard endpoints
    path('merchant/auth/login', MerchantLoginView.as_view(), name='merchant-login'),
    path('merchant/auth/2fa/setup/init', Merchant2FASetupInitView.as_view(), name='merchant-2fa-setup-init'),
    path('merchant/auth/2fa/setup/verify', Merchant2FASetupVerifyView.as_view(), name='merchant-2fa-setup-verify'),
    path('merchant/auth/2fa/verify', Merchant2FAVerifyView.as_view(), name='merchant-2fa-verify'),
    path('merchant/auth/password/change', MerchantPasswordChangeView.as_view(), name='merchant-password-change'),
    
    path('merchant/dashboard/summary', MerchantDashboardSummaryView.as_view(), name='merchant-dashboard-summary'),
    path('merchant/deposits/', MerchantDepositListView.as_view(), name='merchant-deposits'),
    path('merchant/withdrawals/', MerchantWithdrawalListView.as_view(), name='merchant-withdrawals'),
    path('merchant/withdraw/request', MerchantWithdrawalRequestView.as_view(), name='merchant-withdraw-request'),
    path('merchant/api-credentials', MerchantCredentialsView.as_view(), name='merchant-credentials'),
    path('merchant/api-credentials/regenerate', MerchantCredentialsRegenerateView.as_view(), name='merchant-credentials-regenerate'),
    path('merchant/test-deposit/', MerchantTestDepositView.as_view(), name='merchant-test-deposit'),
    path('merchant/deposit/status/', MerchantDepositStatusView.as_view(), name='merchant-deposit-status'),

    # 4. Super Admin Panel endpoints
    path('admin-api/dashboard', AdminDashboardStatsView.as_view(), name='admin-dashboard'),
    path('admin-api/users/reset-2fa', AdminReset2FAView.as_view(), name='admin-reset-2fa'),
    path('admin-api/users/reset-password', AdminResetPasswordView.as_view(), name='admin-reset-password'),
    
    path('admin-api/transactions/deposits/', AdminDepositsListView.as_view(), name='admin-all-deposits'),
    path('admin-api/transactions/withdrawals/', AdminWithdrawalsListView.as_view(), name='admin-all-withdrawals'),
    path('admin-api/transactions/withdrawals/<uuid:pk>/proceed/', AdminProceedWithdrawalView.as_view(), name='admin-proceed-withdrawal'),
    path('admin-api/rspay/balance', AdminRSPayBalanceView.as_view(), name='admin-rspay-balance'),
    path('admin-api/rspay/test-connection', AdminRSPayTestConnectionView.as_view(), name='admin-rspay-test-connection'),
    path('admin-api/rspay/check-utr', AdminRSPayCheckUtrView.as_view(), name='admin-rspay-check-utr'),
    path('admin-api/rspay/receipt/<str:merchant_order_id>', AdminRSPayReceiptView.as_view(), name='admin-rspay-receipt'),
    path('admin-api/platform-config/', PlatformConfigView.as_view(), name='admin-platform-config'),
    
    # Register Merchant ViewSet CRUD patterns
    path('', include(router.urls)),

    # 5. Upstream WatchPay Mock Simulator & Cashier
    path('mock/watchpay/pay/web', mock_watchpay_create_payin, name='mock-watchpay-create-payin'),
    path('mock/watchpay/query/pay', mock_watchpay_query_payin, name='mock-watchpay-query-payin'),
    path('mock/watchpay/pay/transfer', mock_watchpay_create_payout, name='mock-watchpay-create-payout'),
    path('mock/watchpay/query/transfer', mock_watchpay_query_payout, name='mock-watchpay-query-payout'),
    path('mock/watchpay/query/balance', mock_watchpay_balance, name='mock-watchpay-balance'),
    path('mock/watchpay/cashier/<str:platform_order_id>/', mock_watchpay_cashier_page, name='mock-watchpay-cashier'),

    # Legacy Mock Simulator & Cashier
    path('mock/rspay/apii/in/createOrder', mock_rspay_create_deposit, name='mock-rspay-create-deposit'),
    path('mock/rspay/apii/out/createOrder', mock_rspay_create_payout, name='mock-rspay-create-payout'),
    path('mock/rspay/apii/in/queryOrder', mock_rspay_query_deposit, name='mock-rspay-query-deposit'),
    path('mock/rspay/apii/out/queryOrder', mock_rspay_query_payout, name='mock-rspay-query-payout'),
    path('mock/rspay/apii/bal', mock_rspay_balance, name='mock-rspay-balance'),
    path('mock/rspay/apii/in/utr/bu', mock_rspay_bind_utr, name='mock-rspay-bind-utr'),
    path('mock/rspay/apii/in/utr/cha', mock_rspay_check_utr, name='mock-rspay-check-utr'),
    path('mock/rspay/apii/dfOuterPZ', mock_rspay_receipt, name='mock-rspay-receipt'),
    path('pay/error/', cashier_error_page, name='pay-error'),
    path('mock/cashier/<str:platform_order_id>/', mock_cashier_page, name='mock-cashier-page'),
]
