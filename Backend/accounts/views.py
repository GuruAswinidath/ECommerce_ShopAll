from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.core.exceptions import ValidationError as CoreValidationError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from integrations.whatsapp import build_otp_message, send_whatsapp_message

from .email_service import send_otp_email
from .models import ROLE_CUSTOMER, User
from .otp import generate_and_store_otp, verify_and_consume_otp
from .serializers import UserSerializer
from .tokens import issue_tokens


class SignupView(APIView):
    """FR-AUTH-001 / US-001."""

    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        full_name = (data.get('full_name') or '').strip()
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        phone = data.get('phone') or None
        whatsapp_number = data.get('whatsapp_number') or phone

        errors = {}
        if not full_name:
            errors['full_name'] = ['This field is required.']
        try:
            validate_email(email)
        except CoreValidationError:
            errors['email'] = ['Enter a valid email address.']
        if len(password) < 8:
            errors['password'] = ['Password must be at least 8 characters.']
        else:
            try:
                validate_password(password)
            except DjangoValidationError as exc:
                errors['password'] = list(exc.messages)

        if errors:
            return Response(errors, status=422)

        if User.objects.filter(email=email).exists():
            return Response({'detail': 'Email already registered'}, status=400)
        if phone and User.objects.filter(phone=phone).exists():
            return Response({'detail': 'Phone already registered'}, status=400)

        user = User.objects.create_user(
            email=email,
            full_name=full_name,
            password=password,
            phone=phone,
            whatsapp_number=whatsapp_number,
            role=ROLE_CUSTOMER,
            is_active=True,
            is_verified=False,
        )

        otp = generate_and_store_otp(user.email)
        send_otp_email(user.email, otp, purpose='verification')

        return Response(
            {'message': 'Account created. Check your email for the verification code.', 'user_id': user.id},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """FR-AUTH-002 / US-002."""

    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').strip().lower()
        password = request.data.get('password') or ''

        user = User.objects.filter(email=email).first()
        if user is None or not user.check_password(password):
            return Response({'detail': 'Invalid email or password'}, status=401)

        if not user.is_active:
            return Response({'detail': 'This account has been deactivated'}, status=403)

        access_token, refresh_token = issue_tokens(user)
        return Response({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': UserSerializer(user).data,
        })


class ForgotPasswordView(APIView):
    """FR-AUTH-003 / FR-AUTH-004 / US-003 — always returns 200 to prevent enumeration."""

    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').strip().lower() or None
        phone = (request.data.get('phone') or '').strip() or None

        if email:
            user = User.objects.filter(email=email).first()
            if user:
                otp = generate_and_store_otp(email)
                send_otp_email(email, otp, purpose='reset')
        elif phone:
            user = User.objects.filter(phone=phone).first()
            if user:
                otp = generate_and_store_otp(phone)
                send_whatsapp_message(user.whatsapp_number or phone, build_otp_message(otp))

        return Response({'message': 'If an account exists, a verification code has been sent.'})


class VerifyOtpResetView(APIView):
    """FR-AUTH-005 / US-003."""

    permission_classes = [AllowAny]

    def post(self, request):
        identifier = (request.data.get('email') or request.data.get('phone') or '').strip()
        otp = (request.data.get('otp') or '').strip()
        new_password = request.data.get('new_password') or ''

        if not identifier or not otp or len(new_password) < 8:
            return Response({'detail': 'Invalid request'}, status=400)

        if not verify_and_consume_otp(identifier.lower() if '@' in identifier else identifier, otp):
            return Response({'detail': 'Invalid or expired OTP'}, status=400)

        user = User.objects.filter(email=identifier.lower()).first() or User.objects.filter(phone=identifier).first()
        if not user:
            return Response({'detail': 'Invalid or expired OTP'}, status=400)

        user.set_password(new_password)
        user.save(update_fields=['password'])
        return Response({'message': 'Password reset successful'})


class VerifyEmailView(APIView):
    """FR-AUTH-005 (email verification variant)."""

    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get('email') or '').strip().lower()
        otp = (request.data.get('otp') or '').strip()

        if not verify_and_consume_otp(email, otp):
            return Response({'detail': 'Invalid or expired OTP'}, status=400)

        user = User.objects.filter(email=email).first()
        if not user:
            return Response({'detail': 'Invalid or expired OTP'}, status=400)

        user.is_verified = True
        user.save(update_fields=['is_verified'])
        return Response({'message': 'Email verified successfully'})


class GoogleSignInView(APIView):
    """Google Identity Services sign-in — verifies the ID token, then issues
    the same JWT pair as regular login (find-or-create on first sign-in)."""

    permission_classes = [AllowAny]

    def post(self, request):
        credential = request.data.get('credential')
        if not credential:
            return Response({'detail': 'credential is required'}, status=400)
        if not settings.GOOGLE_CLIENT_ID:
            return Response({'detail': 'Google Sign-In is not configured'}, status=500)

        try:
            payload = google_id_token.verify_oauth2_token(
                credential, google_requests.Request(), settings.GOOGLE_CLIENT_ID,
            )
        except ValueError:
            return Response({'detail': 'Invalid Google credential'}, status=401)

        email = (payload.get('email') or '').strip().lower()
        if not email:
            return Response({'detail': 'Google account has no email'}, status=400)

        user = User.objects.filter(email=email).first()
        if user is None:
            user = User(
                email=email,
                full_name=payload.get('name') or email.split('@')[0],
                avatar_url=payload.get('picture'),
                role=ROLE_CUSTOMER,
                is_active=True,
                is_verified=bool(payload.get('email_verified', True)),
            )
            user.set_unusable_password()
            user.save()

        if not user.is_active:
            return Response({'detail': 'This account has been deactivated'}, status=403)

        access_token, refresh_token = issue_tokens(user)
        return Response({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': UserSerializer(user).data,
        })
