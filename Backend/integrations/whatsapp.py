import logging

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)


def format_phone(phone: str) -> str:
    """LLD §3.5 — E.164 without '+' prefix, defaults to India country code."""
    phone = phone.strip().replace(' ', '').replace('-', '')
    if phone.startswith('+'):
        phone = phone[1:]
    if not phone.startswith('91') and len(phone) == 10:
        phone = '91' + phone
    return phone


def send_whatsapp_message(phone: str, text: str) -> bool:
    """Sends a text message via Meta WhatsApp Cloud API (HLD §6.2).

    Never raises — callers (OTP delivery, order receipts) must not be
    blocked by WhatsApp failures (RA-003).
    """
    if not settings.WHATSAPP_ACCESS_TOKEN or not settings.WHATSAPP_PHONE_NUMBER_ID:
        logger.warning('WhatsApp not configured; skipping send to %s', phone)
        return False

    url = (
        f'https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/'
        f'{settings.WHATSAPP_PHONE_NUMBER_ID}/messages'
    )
    headers = {'Authorization': f'Bearer {settings.WHATSAPP_ACCESS_TOKEN}'}
    payload = {
        'messaging_product': 'whatsapp',
        'to': format_phone(phone),
        'type': 'text',
        'text': {'body': text},
    }
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
        return True
    except Exception:
        logger.exception('WhatsApp send failed for %s', phone)
        return False


def build_otp_message(otp: str) -> str:
    return f'Your ShopAll verification code is {otp}. It expires in 5 minutes.'


def build_order_receipt_message(order) -> str:
    lines = [
        f'ShopAll Order Confirmation',
        f'Order #: {order.order_number}',
        '',
        'Items:',
    ]
    for item in order.items.all():
        lines.append(f'  {item.quantity} x {item.product.name} @ Rs.{item.unit_price:.2f} = Rs.{item.total_price:.2f}')
    lines += [
        '',
        f'Subtotal: Rs.{order.subtotal:.2f}',
    ]
    if order.discount_amount:
        lines.append(f'Discount: -Rs.{order.discount_amount:.2f}')
    lines.append(f'Total: Rs.{order.total_amount:.2f}')
    lines.append('')
    lines.append('Thank you for shopping with ShopAll!')
    return '\n'.join(lines)
