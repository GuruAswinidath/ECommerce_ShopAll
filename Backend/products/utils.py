import re

from .models import Product


def generate_unique_slug(name: str) -> str:
    """LLD §3.6 — e.g. 'Basmati Rice 5kg' -> 'basmati-rice-5kg', deduped with a counter."""
    base_slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    slug = base_slug
    count = 1
    while Product.objects.filter(slug=slug).exists():
        count += 1
        slug = f'{base_slug}-{count}'
    return slug
