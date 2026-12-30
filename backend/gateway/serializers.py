from rest_framework import serializers
from django.contrib.auth.models import User
from .models import PlatformConfig, Merchant, DepositOrder, WithdrawalOrder, WebhookLog


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name']
        extra_kwargs = {
            'password': {'write_only': True}
        }


class PlatformConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformConfig
        fields = '__all__'


class MerchantSerializer(serializers.ModelSerializer):
    user = UserSerializer(required=False)
    wallet_balance = serializers.DecimalField(max_digits=18, decimal_places=2, read_only=True)
    pending_balance = serializers.DecimalField(max_digits=18, decimal_places=2, read_only=True)
    merchant_id = serializers.CharField(read_only=True)
    api_key = serializers.UUIDField(read_only=True)
    api_secret = serializers.CharField(read_only=True)

    class Meta:
        model = Merchant
        fields = [
            'id', 'user', 'name', 'email', 'phone', 
            'merchant_id', 'api_key', 'api_secret', 
            'wallet_balance', 'pending_balance', 
            'is_active', 'is_red_flagged', 'notify_url', 'redirect_url', 
            'ip_whitelist', 'deposit_fee_percent', 'withdrawal_fee_percent',
            'created_at', 'updated_at'
        ]

    def create(self, validated_data):
        user_data = validated_data.pop('user', None)
        merchant = Merchant.objects.create(**validated_data)
        
        # If user data is provided, create the linked User
        if user_data:
            username = user_data.get('username', merchant.email)
            password = user_data.get('password', 'WinpeyTempPassword123!')
            user = User.objects.create_user(
                username=username,
                email=merchant.email,
                password=password,
                first_name=merchant.name
            )
            merchant.user = user
            merchant.save()
            
        return merchant

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', None)
        if user_data and instance.user:
            user = instance.user
            if 'username' in user_data:
                user.username = user_data['username']
            if 'password' in user_data:
                user.set_password(user_data['password'])
            if 'first_name' in user_data:
                user.first_name = user_data['first_name']
            user.save()
            
        return super().update(instance, validated_data)


class DepositOrderSerializer(serializers.ModelSerializer):
    merchant_name = serializers.CharField(source='merchant.name', read_only=True)
    merchant_code = serializers.CharField(source='merchant.merchant_id', read_only=True)

    class Meta:
        model = DepositOrder
        fields = '__all__'


class WithdrawalOrderSerializer(serializers.ModelSerializer):
    merchant_name = serializers.CharField(source='merchant.name', read_only=True)
    merchant_code = serializers.CharField(source='merchant.merchant_id', read_only=True)
    merchant_is_red_flagged = serializers.BooleanField(source='merchant.is_red_flagged', read_only=True)

    class Meta:
        model = WithdrawalOrder
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        is_admin = bool(request and request.user and (request.user.is_staff or request.user.is_superuser))
        if not is_admin:
            # Never expose internal Red Flag status or admin notes to merchants
            data.pop('merchant_is_red_flagged', None)
            data.pop('admin_note', None)
        return data


class WebhookLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookLog
        fields = '__all__'
