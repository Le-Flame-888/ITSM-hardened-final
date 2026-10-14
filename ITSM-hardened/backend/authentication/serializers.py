from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.cache import cache
from organizations.models import Direction
from organizations.serializers import DirectionSerializer
from config.utils import sanitize_string, validate_email, validate_sql_injection, validate_path_traversal
import logging

logger = logging.getLogger('sigai.audit')

User = get_user_model()

# Account-level brute-force lockout (SEC: login had no lockout, only a
# spoofable IP-based throttle). Keyed by normalized email rather than IP so
# it cannot be bypassed by rotating source IPs / forged X-Forwarded-For.
LOGIN_FAILURE_THRESHOLD = 5
LOGIN_LOCKOUT_SECONDS = 15 * 60


def _lockout_key(email: str) -> str:
    return f'login_lockout:{email}'


def _failure_key(email: str) -> str:
    return f'login_failures:{email}'


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['mfa_token'] = serializers.CharField(required=False, allow_blank=True)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token['email'] = user.email
        token['nom'] = user.nom
        token['prenom'] = user.prenom
        token['role'] = user.role
        token['direction_id'] = str(user.direction_id) if user.direction_id else None
        return token

    def validate(self, attrs):
        # The frontend sends 'email' and 'password'.
        # TokenObtainPairSerializer expects the field named in self.username_field (which is 'email').
        # We don't need to rename it to 'username' if username_field is already 'email'.

        # If the frontend sent 'username' instead of 'email', we map it correctly.
        if 'username' in attrs and self.username_field == 'email' and 'email' not in attrs:
            attrs['email'] = attrs.pop('username')

        email = (attrs.get('email') or '').strip().lower()

        if email and cache.get(_lockout_key(email)):
            # Deliberately generic message: don't confirm whether the
            # account exists, only that it can't sign in right now.
            raise serializers.ValidationError(
                'Compte temporairement verrouillé suite à plusieurs échecs '
                'de connexion. Réessayez plus tard.'
            )

        try:
            data = super().validate(attrs)
        except AuthenticationFailed:
            # NOTE: TokenObtainSerializer.validate() raises
            # rest_framework.exceptions.AuthenticationFailed (imported
            # internally by simplejwt as `exceptions.AuthenticationFailed`),
            # not rest_framework_simplejwt.exceptions.AuthenticationFailed.
            # Catching the wrong (simplejwt) subclass here previously meant
            # this except block never matched, so failed attempts were
            # silently never recorded and the lockout below could never
            # trigger. Catch DRF's base class — simplejwt's own subclass is
            # still caught too via normal exception polymorphism.
            if email:
                failures = cache.get(_failure_key(email), 0) + 1
                cache.set(_failure_key(email), failures, LOGIN_LOCKOUT_SECONDS)
                if failures >= LOGIN_FAILURE_THRESHOLD:
                    cache.set(_lockout_key(email), True, LOGIN_LOCKOUT_SECONDS)
                    cache.delete(_failure_key(email))
                    logger.warning(f"Account locked after repeated failed logins: {email}")
            raise

        # Successful password authentication: clear any failure counter.
        if email:
            cache.delete(_failure_key(email))

        # Check if user is an admin and has MFA enabled
        if self.user.role in ['super_admin', 'it_admin'] and self.user.mfa_enabled:
            mfa_token = attrs.get('mfa_token', '')
            if not mfa_token:
                return {
                    'requires_mfa': True,
                    'message': 'MFA token required for admin users'
                }
            if not self.user.verify_mfa_token(mfa_token):
                raise serializers.ValidationError({'mfa_token': 'Invalid MFA token'})
            logger.info(f"MFA verified for user: {self.user.email}")

        # Standard response includes token and serialized user info
        data['user'] = UserSerializer(self.user).data
        return data


class UserSerializer(serializers.ModelSerializer):
    direction_detail = DirectionSerializer(source='direction', read_only=True, allow_null=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'nom', 'prenom', 'role',
            'direction', 'direction_detail', 'is_active',
            'last_login', 'created_at',
            'email_notifications', 'warranty_alerts', 'licence_alerts', 'audit_alerts',
            'mfa_enabled'
        ]
        read_only_fields = ['id', 'last_login', 'created_at']


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['email', 'nom', 'prenom', 'role', 'direction', 'password']

    def validate_email(self, value):
        # Validate email format
        if not validate_email(value):
            raise serializers.ValidationError("Format d'email invalide")
        
        # Check for SQL injection
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in email: {value}")
            raise serializers.ValidationError("Données invalides")
        
        return sanitize_string(value.lower(), max_length=255)
    
    def validate_nom(self, value):
        # Check for SQL injection
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in nom: {value}")
            raise serializers.ValidationError("Données invalides")
        
        return sanitize_string(value, max_length=100)
    
    def validate_prenom(self, value):
        # Check for SQL injection
        if validate_sql_injection(value):
            logger.warning(f"SQL injection attempt in prenom: {value}")
            raise serializers.ValidationError("Données invalides")
        
        return sanitize_string(value, max_length=100)

    def validate_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages))
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        
        logger.info(f"User created: {user.email}")
        
        return user


class PublicUserCreateSerializer(UserCreateSerializer):
    """Least-privilege serializer for unauthenticated registration."""

    class Meta(UserCreateSerializer.Meta):
        fields = ['email', 'nom', 'prenom', 'password']

    def create(self, validated_data):
        validated_data['role'] = User.Role.EMPLOYEE
        validated_data['direction'] = None
        return super().create(validated_data)


class MFASetupSerializer(serializers.Serializer):
    """Serializer for MFA setup - generates a secret and QR code URI"""
    def to_representation(self, instance):
        user = self.context['request'].user
        secret = user.mfa_secret or user.generate_mfa_secret()
        
        # Generate QR code URI for authenticator apps
        totp = user.get_mfa_totp()
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name='SIGAI - Ministry of Tourism'
        )
        
        from authentication.qr import provisioning_qr_data_url
        return {
            'secret': secret,
            'qr_code': provisioning_qr_data_url(provisioning_uri),
            'message': 'Scan this QR code with your authenticator app'
        }


class MFAVerifySerializer(serializers.Serializer):
    """Serializer for verifying MFA token during setup"""
    token = serializers.CharField(max_length=6, required=True)
    
    def validate_token(self, value):
        user = self.context['request'].user
        if not user.verify_mfa_token(value, check_enabled=False):
            raise serializers.ValidationError("Invalid MFA token")
        return value
    
    def save(self):
        user = self.context['request'].user
        user.mfa_enabled = True
        user.save(update_fields=['mfa_enabled'])
        return user


class MFADisableSerializer(serializers.Serializer):
    """Serializer for disabling MFA"""
    token = serializers.CharField(max_length=6, required=True)
    
    def validate_token(self, value):
        user = self.context['request'].user
        if not user.verify_mfa_token(value):
            raise serializers.ValidationError("Invalid MFA token")
        return value
    
    def save(self):
        user = self.context['request'].user
        user.mfa_enabled = False
        user.mfa_secret = None
        user.mfa_backup_codes = None
        user.save()
        return user
