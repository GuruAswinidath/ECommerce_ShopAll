from django.urls import path

from .views import (
    ForgotPasswordView,
    GoogleSignInView,
    LoginView,
    SignupView,
    VerifyEmailView,
    VerifyOtpResetView,
)

urlpatterns = [
    path('signup', SignupView.as_view(), name='signup'),
    path('login', LoginView.as_view(), name='login'),
    path('google', GoogleSignInView.as_view(), name='google-signin'),
    path('forgot-password', ForgotPasswordView.as_view(), name='forgot-password'),
    path('verify-otp-reset', VerifyOtpResetView.as_view(), name='verify-otp-reset'),
    path('verify-email', VerifyEmailView.as_view(), name='verify-email'),
]
