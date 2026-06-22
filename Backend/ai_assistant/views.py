import logging

from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .claude_client import extract_items_from_document, match_items_to_catalog, support_chat

logger = logging.getLogger(__name__)

ALLOWED_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp', 'application/pdf'}


class ScanOrderListView(APIView):
    """FR-AI-001 / US-007."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        uploaded_file = request.FILES.get('file')
        if uploaded_file is None:
            return Response({'detail': 'A file is required'}, status=400)

        content_type = uploaded_file.content_type
        if content_type not in ALLOWED_CONTENT_TYPES:
            return Response(
                {'detail': 'Unsupported file type. Use JPEG, PNG, WebP, or PDF.'}, status=400,
            )
        if uploaded_file.size > settings.MAX_UPLOAD_SIZE_BYTES:
            return Response({'detail': 'File exceeds the 10 MB limit'}, status=400)

        file_bytes = uploaded_file.read()

        try:
            extracted_items = extract_items_from_document(file_bytes, content_type)

            catalog = list(
                Product.objects.filter(is_active=True).values('id', 'name', 'price', 'tags')[:500]
            )
            match_result = match_items_to_catalog(extracted_items, catalog)
        except Exception:
            logger.exception('Claude AI list scan failed')
            return Response({'detail': 'AI service unavailable: list scan failed'}, status=500)

        return Response({
            'extracted_items': extracted_items,
            'matched_products': match_result['matched'],
            'unmatched_items': match_result['unmatched'],
            'message': f"Matched {len(match_result['matched'])} of {len(extracted_items)} items.",
        })


class SupportChatView(APIView):
    """FR-AI-002 / US-008."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        message = (request.data.get('message') or '').strip()
        if not message:
            return Response({'detail': 'message is required'}, status=400)

        conversation_history = request.data.get('conversation_history') or []

        try:
            reply = support_chat(message, conversation_history)
        except Exception:
            logger.exception('Claude AI support chat failed')
            return Response({'detail': 'AI service unavailable: chat failed'}, status=500)

        updated_history = list(conversation_history) + [
            {'role': 'user', 'content': message},
            {'role': 'assistant', 'content': reply},
        ]

        return Response({'reply': reply, 'updated_history': updated_history})
