from django.conf import settings
from django.http import HttpResponse
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class WhatsAppWebhookView(APIView):
    """GET /api/v1/whatsapp/webhook — Meta hub.challenge verification (HLD §6.2)."""

    permission_classes = [AllowAny]

    def get(self, request):
        mode = request.query_params.get('hub.mode')
        token = request.query_params.get('hub.verify_token')
        challenge = request.query_params.get('hub.challenge')

        if mode == 'subscribe' and token == settings.WHATSAPP_VERIFY_TOKEN:
            return HttpResponse(challenge, content_type='text/plain')
        return Response({'detail': 'Verification failed'}, status=403)

    def post(self, request):
        # Inbound message/status events are not processed in Phase 1.
        return Response({'status': 'received'})
