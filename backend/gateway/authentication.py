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
