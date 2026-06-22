import json
import logging
import re

import anthropic
from django.conf import settings

logger = logging.getLogger(__name__)

SUPPORT_CHAT_SYSTEM_PROMPT = (
    "You are the ShopAll assistant, a helpful customer support agent for the ShopAll "
    "e-commerce marketplace (groceries, clothing, electronics, food, and more). "
    "You help customers with questions about products, their orders, promo codes, "
    "and navigating the app. Be concise and friendly. Never quote or commit to a "
    "specific price for any product — always tell the customer to check the live "
    "product page for current pricing. If you don't know something specific to "
    "this store, say so honestly instead of guessing."
)

MAX_CHAT_TURNS = 10


def _client():
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _extract_json(text: str):
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    raise ValueError(f'Could not parse JSON from Claude response: {text[:200]}')


def extract_items_from_document(file_bytes: bytes, content_type: str) -> list[str]:
    """LLD §3.7 Phase 1 — vision extraction of item names from a printed document."""
    import base64

    encoded = base64.b64encode(file_bytes).decode('utf-8')

    if content_type == 'application/pdf':
        content_block = {
            'type': 'document',
            'source': {'type': 'base64', 'media_type': content_type, 'data': encoded},
        }
    else:
        content_block = {
            'type': 'image',
            'source': {'type': 'base64', 'media_type': content_type, 'data': encoded},
        }

    prompt = (
        'This document is a printed shopping list or order list. Extract every '
        'distinct item name mentioned (ignore prices, quantities written separately, '
        'and headers). Respond with ONLY a JSON array of strings, e.g. '
        '["Rice 5kg", "Tomatoes", "Blue T-Shirt XL"]. No other text.'
    )

    response = _client().messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=1000,
        messages=[{
            'role': 'user',
            'content': [content_block, {'type': 'text', 'text': prompt}],
        }],
    )
    text = ''.join(block.text for block in response.content if block.type == 'text')
    items = _extract_json(text)
    return [str(item) for item in items]


def match_items_to_catalog(items: list[str], catalog: list[dict]) -> dict:
    """LLD §3.7 Phase 2 — semantic matching of extracted items against the product catalog."""
    prompt = (
        'You are matching a customer\'s shopping list against a product catalog.\n\n'
        f'Extracted items:\n{json.dumps(items)}\n\n'
        f'Product catalog (id, name, price, tags):\n{json.dumps(catalog)}\n\n'
        'For each extracted item, find the best matching catalog product by name/tags '
        'similarity. Respond with ONLY this JSON shape, no other text:\n'
        '{"matched": [{"item": "<extracted text>", "product_id": <id>, '
        '"product_name": "<name>", "quantity": 1, "price": <price>, '
        '"confidence": "high"|"medium"|"low"}], "unmatched": ["<extracted text>", ...]}'
    )

    response = _client().messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=2000,
        messages=[{'role': 'user', 'content': prompt}],
    )
    text = ''.join(block.text for block in response.content if block.type == 'text')
    result = _extract_json(text)
    return {
        'matched': result.get('matched', []),
        'unmatched': result.get('unmatched', []),
    }


def support_chat(message: str, conversation_history: list[dict]) -> str:
    """FR-AI-002 — text-only support chat, max 10 prior turns sent (LLD §3.7/HLD §6.1)."""
    trimmed_history = conversation_history[-MAX_CHAT_TURNS:] if conversation_history else []
    messages = []
    for turn in trimmed_history:
        role = turn.get('role')
        content = turn.get('content')
        if role in ('user', 'assistant') and content:
            messages.append({'role': role, 'content': content})
    messages.append({'role': 'user', 'content': message})

    response = _client().messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=1024,
        system=SUPPORT_CHAT_SYSTEM_PROMPT,
        messages=messages,
    )
    return ''.join(block.text for block in response.content if block.type == 'text')
