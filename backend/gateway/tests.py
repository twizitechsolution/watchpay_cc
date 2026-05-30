from django.test import TestCase, RequestFactory
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import AccessToken

from gateway.models import UserSecurity, SecurityAuditLog
from gateway.utils import (
    encrypt_totp_secret,
    decrypt_totp_secret,
    log_security_action
)
from gateway.authentication import TwoFactorJWTAuthentication

import pyotp

class SecurityCoreTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testmerchant', password='Password123!')
        self.factory = RequestFactory()

    def test_totp_encryption_decryption(self):
        # Generate a standard base32 secret
        raw_secret = pyotp.random_base32()
        
        # Encrypt the secret
        encrypted = encrypt_totp_secret(raw_secret)
        self.assertNotEqual(raw_secret, encrypted)
        
        # Decrypt the secret
        decrypted = decrypt_totp_secret(encrypted)
        self.assertEqual(raw_secret, decrypted)

    def test_user_security_model(self):
        # Verify model relationships and fields
        raw_secret = pyotp.random_base32()
        encrypted = encrypt_totp_secret(raw_secret)
        
        security = UserSecurity.objects.create(
            user=self.user,
            two_factor_secret=encrypted,
            two_factor_enabled=True,
            two_factor_confirmed_at=timezone.now(),
            force_two_factor_setup=False
        )
        
        self.assertEqual(security.user.username, 'testmerchant')
        self.assertTrue(security.two_factor_enabled)
        self.assertEqual(decrypt_totp_secret(security.two_factor_secret), raw_secret)

    def test_security_audit_log(self):
        request = self.factory.get('/some-path')
        # Simulate log action
        log_security_action(
            user=self.user,
            action="TEST_ACTION",
            request=request,
            details="Unit test audit log validation"
        )
        
        logs = SecurityAuditLog.objects.filter(user=self.user, action="TEST_ACTION")
        self.assertEqual(logs.count(), 1)
        self.assertEqual(logs.first().details, "Unit test audit log validation")


class TwoFactorAuthenticationMiddlewareTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testmerchant2', password='Password123!')
        self.auth = TwoFactorJWTAuthentication()
        self.factory = RequestFactory()

    def test_jwt_2fa_pending_rejection(self):
        # Create a pending JWT (2FA not verified yet)
        token = AccessToken.for_user(self.user)
        token['is_2fa_verified'] = False
        token['role'] = 'merchant'
        
        request = self.factory.get('/merchant/dashboard/summary', HTTP_AUTHORIZATION=f'Bearer {token}')
        
        # This is a dashboard route, so it should raise AuthenticationFailed
        with self.assertRaises(AuthenticationFailed) as context:
            self.auth.authenticate(request)
        self.assertIn("2FA verification pending", str(context.exception))

    def test_jwt_2fa_verified_acceptance(self):
        # Create a verified JWT (2FA verified)
        token = AccessToken.for_user(self.user)
        token['is_2fa_verified'] = True
        token['role'] = 'merchant'
        
        request = self.factory.get('/merchant/dashboard/summary', HTTP_AUTHORIZATION=f'Bearer {token}')
        
        # Authenticaton should succeed
        auth_result = self.auth.authenticate(request)
        self.assertIsNotNone(auth_result)
        self.assertEqual(auth_result[0], self.user)

    def test_jwt_bypass_routes(self):
        # Public or webhook routes should bypass the 2FA pending check
        token = AccessToken.for_user(self.user)
        token['is_2fa_verified'] = False
        
        # 2FA verify endpoint itself should bypass
        request_verify = self.factory.post('/merchant/auth/2fa/verify', HTTP_AUTHORIZATION=f'Bearer {token}')
        try:
            auth_result = self.auth.authenticate(request_verify)
            # Should not raise AuthenticationFailed
        except AuthenticationFailed:
            self.fail("Bypass route /merchant/auth/2fa/verify raised AuthenticationFailed unexpectedly")
