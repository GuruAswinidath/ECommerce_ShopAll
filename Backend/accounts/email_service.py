import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives

logger = logging.getLogger(__name__)

OTP_HTML_TEMPLATE = """
<div style="font-family:Arial,sans-serif;max-width:480px;margin:0 auto;padding:24px;
            border:1px solid #e5e7eb;border-radius:8px;">
  <h2 style="color:#16a34a;">ShopAll</h2>
  <p>Your one-time password is:</p>
  <div style="font-size:28px;font-weight:bold;letter-spacing:4px;
              background:#f3f4f6;padding:12px 16px;border-radius:6px;text-align:center;">
    {otp}
  </div>
  <p style="color:#6b7280;font-size:13px;">This code expires in 5 minutes.
  If you did not request this, you can safely ignore this email.</p>
</div>
"""


def send_otp_email(to_email: str, otp: str, purpose: str = 'verification') -> bool:
    subject = 'Your ShopAll verification code' if purpose == 'verification' else 'Your ShopAll password reset code'
    html = OTP_HTML_TEMPLATE.format(otp=otp)
    text = f'Your ShopAll OTP is {otp}. It expires in 5 minutes.'
    try:
        message = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [to_email])
        message.attach_alternative(html, 'text/html')
        message.send(fail_silently=False)
        return True
    except Exception:
        logger.exception('Failed to send OTP email to %s', to_email)
        return False
