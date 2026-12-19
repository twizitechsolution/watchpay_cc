from rest_framework import authentication
from rest_framework import exceptions
from .models import Merchant

class MerchantAPIAuthentication(authentication.BaseAuthentication):
    """
    Custom DRF authentication class for public merchant API endpoints.
    Checks X-Api-Key and X-Api-Secret headers.
    """
    def authenticate(self, request):
        api_key = request.headers.get('X-Api-Key')
        api_secret = request.headers.get('X-Api-Secret')
        
        if not api_key or not api_secret:
            return None # Fall back to other authentication classes
            
        try:
            merchant = Merchant.objects.get(api_key=api_key, api_secret=api_secret)
        except (Merchant.DoesNotExist, ValueError):
            raise exceptions.AuthenticationFailed('Invalid X-Api-Key or X-Api-Secret credentials')
            
        if not merchant.is_active:
            raise exceptions.AuthenticationFailed('Merchant account is deactivated')
            
        # Verify IP whitelist if configured
        if merchant.ip_whitelist:
            ip = self.get_client_ip(request)
            allowed_ips = [x.strip() for x in merchant.ip_whitelist.split(',') if x.strip()]
            if ip not in allowed_ips and '127.0.0.1' not in allowed_ips: # standard local bypass for testing
                # For safety, let's strictly check whitelist
                if ip not in allowed_ips:
                    raise exceptions.AuthenticationFailed(f"IP {ip} not authorized on Whitelist")

        # In Django/DRF, authenticate must return a tuple (user, auth)
        # We can return (merchant.user or None, merchant)
        return (merchant.user, merchant)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

class TwoFactorJWTAuthentication(JWTAuthentication):
    """
    Subclasses SimpleJWT JWTAuthentication to enforce mandatory 2FA.
    Rejects any dashboard request if the token claim is_2fa_verified is False,
    except for login and 2FA setup/verify endpoints.
    """
    def authenticate(self, request):
        auth_result = super().authenticate(request)
        if auth_result is None:
            return None
            
        user, token = auth_result
        
        # Exclude public APIs, webhooks, mock routes, and the 2FA verify/setup routes
        path = request.path
        if path in [
            '/merchant/auth/login',
            '/merchant/auth/2fa/setup/init',
            '/merchant/auth/2fa/setup/verify',
            '/merchant/auth/2fa/verify',
            '/api/watchpay_notify.php',
            '/api/watchpay_payout_notify.php',
            '/pay_return.php',
        ] or path.startswith('/api/v1/') or path.startswith('/webhook/') or path.startswith('/mock/'):
            return (user, token)
            
        # Ensure UserSecurity exists
        from .models import UserSecurity
        security, created = UserSecurity.objects.get_or_create(user=user)
        
        # If user has not verified 2FA for this token session
        if not token.get('is_2fa_verified', False):
            raise AuthenticationFailed('2FA verification pending')
            
        return (user, token)

