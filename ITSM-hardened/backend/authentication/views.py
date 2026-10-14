from django.db import transaction
from rest_framework import status, viewsets, permissions, throttling, serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.cache import cache
from django.utils import timezone
from datetime import timedelta
from authentication.serializers import (
    CustomTokenObtainPairSerializer,
    UserSerializer,
    UserCreateSerializer,
    PublicUserCreateSerializer,
    MFASetupSerializer,
    MFAVerifySerializer,
    MFADisableSerializer
)
from authentication.permissions import IsAdminDSI, RoleBasedPermission, IsSuperAdmin, IsAdminUser
import logging

logger = logging.getLogger('sigai.audit')

User = get_user_model()

# Custom rate limiting for login attempts
class LoginRateThrottle(throttling.UserRateThrottle):
    rate = '5/m'
    scope = 'login'


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    throttle_classes = [LoginRateThrottle]

    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class CustomTokenRefreshView(TokenRefreshView):
    pass


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response(
                    {"error": "Le refresh token est requis"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            # Log logout
            logger.info(f"User logout: {request.user.email}")
            
            return Response({"success": "Déconnexion réussie"}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.warning(
                "Logout rejected for user %s: invalid refresh token",
                request.user.email,
            )
            return Response(
                {"error": "Refresh token invalide"},
                status=status.HTTP_400_BAD_REQUEST,
            )


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsAdminDSI]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def perform_create(self, serializer):
        user = serializer.save()
        logger.info(f"User created: {user.email} by {self.request.user.email}")
    
    def perform_update(self, serializer):
        user = serializer.save()
        logger.info(f"User updated: {user.email} by {self.request.user.email}")
    
    def perform_destroy(self, instance):
        logger.info(f"User deleted: {instance.email} by {self.request.user.email}")
        instance.delete()


class PublicUserCreateView(APIView):
    """
    Public endpoint for user registration (no authentication required)
    """
    permission_classes = []
    
    def post(self, request):
        serializer = PublicUserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            logger.info(f"Public registration: {user.email}")
            return Response(
                {"message": "Compte créé avec succès"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetRequestThrottle(throttling.AnonRateThrottle):
    rate = '5/hour'
    scope = 'password_reset_request'


class PasswordResetConfirmThrottle(throttling.AnonRateThrottle):
    rate = '20/hour'
    scope = 'password_reset_confirm'


class ResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class ResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(min_length=43, max_length=43, trim_whitespace=False)
    new_password = serializers.CharField(max_length=256, trim_whitespace=False)
    confirm_password = serializers.CharField(max_length=256, trim_whitespace=False)


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [PasswordResetRequestThrottle]

    def post(self, request):
        from authentication.password_reset import enqueue_reset
        data = ResetRequestSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        enqueue_reset(data.validated_data['email'])
        return Response({'message': 'Si un compte existe avec cet email, vous recevrez un lien de réinitialisation.'})


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [PasswordResetConfirmThrottle]

    def post(self, request):
        from authentication.password_reset import reset_password
        data = ResetConfirmSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        values = data.validated_data
        if values['new_password'] != values['confirm_password']:
            return Response({'error': 'Les mots de passe ne correspondent pas.'}, status=400)
        try:
            reset_password(values['token'], values['new_password'])
        except DjangoValidationError as exc:
            return Response({'error': exc.messages}, status=400)
        return Response({'message': 'Mot de passe réinitialisé. Connectez-vous avec votre nouveau mot de passe.'})


class MFASetupView(APIView):
    """
    Setup MFA for administrators only
    """
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
    
    @transaction.atomic
    def post(self, request):
        # Serialize all enrollment mutations against the current database state.
        request.user = User.objects.select_for_update().get(pk=request.user.pk)
        # Only allow administrators to setup MFA
        if request.user.role not in ['super_admin', 'it_admin']:
            return Response(
                {"error": "MFA is only available for administrators"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if request.user.mfa_enabled:
            return Response({'error': 'Le 2FA est déjà activé. Désactivez-le avec un code valide avant de le reconfigurer.'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = MFASetupSerializer(request.user, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK,
                        headers={'Cache-Control': 'no-store', 'Pragma': 'no-cache'})


class MFAVerifyView(APIView):
    """
    Verify MFA token during setup
    """
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
    
    @transaction.atomic
    def post(self, request):
        # Serialize all enrollment mutations against the current database state.
        request.user = User.objects.select_for_update().get(pk=request.user.pk)
        # Only allow administrators to verify MFA
        if request.user.role not in ['super_admin', 'it_admin']:
            return Response(
                {"error": "MFA is only available for administrators"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = MFAVerifySerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            logger.info(f"MFA enabled for user: {request.user.email}")
            return Response(
                {"message": "MFA enabled successfully"},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MFADisableView(APIView):
    """
    Disable MFA for administrators
    """
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]

    @transaction.atomic
    def post(self, request):
        # Serialize all enrollment mutations against the current database state.
        request.user = User.objects.select_for_update().get(pk=request.user.pk)
        # Only allow administrators to disable MFA
        if request.user.role not in ['super_admin', 'it_admin']:
            return Response(
                {"error": "MFA is only available for administrators"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = MFADisableSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            logger.info(f"MFA disabled for user: {request.user.email}")
            return Response(
                {"message": "MFA disabled successfully"},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """
    Change password for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if not old_password or not new_password or not confirm_password:
            return Response(
                {"error": "Tous les champs sont requis"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != confirm_password:
            return Response(
                {"error": "Le nouveau mot de passe ne correspond pas"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Verify old password
        if not request.user.check_password(old_password):
            return Response(
                {"error": "L'ancien mot de passe est incorrect"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate new password
        try:
            validate_password(new_password, request.user)
        except DjangoValidationError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Change password
        request.user.set_password(new_password)
        request.user.save()

        logger.info(f"Password changed for user: {request.user.email}")
        return Response(
            {"message": "Mot de passe changé avec succès"},
            status=status.HTTP_200_OK
        )
