import uuid
from datetime import datetime, timezone


def generate_order_number() -> str:
    """LLD §3.3 — ORD-{YYYYMMDDHHMI}-{6-char UUID hex upper}."""
    timestamp = datetime.now(timezone.utc).strftime('%Y%m%d%H%M')
    suffix = uuid.uuid4().hex[:6].upper()
    return f'ORD-{timestamp}-{suffix}'
