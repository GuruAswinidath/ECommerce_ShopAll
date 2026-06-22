import random

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from accounts.models import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_MANAGER, ROLE_SUPER_ADMIN, User
from discounts.models import Discount
from products.models import Category, Product
from products.utils import generate_unique_slug

CATEGORY_DEFS = [
    ('Groceries', 'groceries', '🛒'),
    ('Electronics', 'electronics', '💻'),
    ('Clothing', 'clothing', '👗'),
    ('Food', 'food', '🍔'),
]

# 10 base items x 5 variants = 50 products per category
PRODUCT_TEMPLATES = {
    'groceries': {
        'bases': [
            'Basmati Rice', 'Sunflower Oil', 'Toor Dal', 'Wheat Flour', 'Sugar',
            'Iodized Salt', 'Tea Powder', 'Coffee Powder', 'Moong Dal', 'Chana Dal',
        ],
        'variants': ['500g', '1kg', '2kg', '5kg', '10kg'],
        'base_price': 40, 'unit': 'pack', 'brand_pool': ['India Gate', 'Fortune', 'Tata', 'Aashirvaad', 'Saffola'],
    },
    'electronics': {
        'bases': [
            'Wireless Mouse', 'Bluetooth Headphones', 'USB-C Cable', 'Power Bank',
            'Smartwatch', 'Laptop Stand', 'Wireless Keyboard', 'Portable Speaker',
            'LED Monitor', 'Webcam',
        ],
        'variants': ['Lite', 'Pro', 'Max', 'Mini', 'Plus'],
        'base_price': 499, 'unit': 'piece', 'brand_pool': ['boAt', 'Mi', 'Logitech', 'Realme', 'Noise'],
    },
    'clothing': {
        'bases': [
            'Cotton T-Shirt', 'Slim Fit Jeans', 'Pullover Hoodie', 'Denim Jacket',
            'Printed Saree', 'Embroidered Kurta', 'Cargo Shorts', 'Wool Sweater',
            'A-Line Dress', 'Baseball Cap',
        ],
        'variants': ['S', 'M', 'L', 'XL', 'XXL'],
        'base_price': 299, 'unit': 'piece', 'brand_pool': ['H&M', 'Levis', 'Allen Solly', 'Fabindia', 'Roadster'],
    },
    'food': {
        'bases': [
            'Potato Chips', 'Chocolate Bar', 'Instant Noodles', 'Glucose Biscuits',
            'Soft Drink', 'Frozen Pizza', 'Vanilla Ice Cream', 'Granola Bar',
            'Mixed Fruit Juice', 'Mango Pickle',
        ],
        'variants': ['Classic', 'Spicy', 'Family Pack', 'Mini Pack', 'Combo Pack'],
        'base_price': 20, 'unit': 'pack', 'brand_pool': ['Lays', 'Cadbury', 'Maggi', 'Britannia', 'Amul'],
    },
}

# One descriptive sentence per base item, written to read naturally regardless
# of which variant/brand gets appended to it (see _build_description below).
BASE_ITEM_DESCRIPTIONS = {
    # Groceries
    'Basmati Rice': 'Long-grain, naturally aromatic basmati rice that cooks up fluffy and fragrant — perfect for biryani, pulao, or a simple everyday side.',
    'Sunflower Oil': 'A light, heart-friendly cooking oil with a high smoke point, ideal for everyday frying, sautéing, and deep-frying.',
    'Toor Dal': 'Protein-rich split pigeon peas, the base of a comforting dal tadka, sambar, or a quick weeknight curry.',
    'Wheat Flour': 'Stone-ground whole wheat flour milled for soft, wholesome rotis and chapatis every single day.',
    'Sugar': 'Fine, free-flowing refined sugar that dissolves easily — perfect for tea, coffee, and baking.',
    'Iodized Salt': 'Free-flowing iodized salt fortified to support everyday nutritional needs in every meal.',
    'Tea Powder': 'A robust, full-bodied tea blend that brews a rich, aromatic cup morning after morning.',
    'Coffee Powder': 'A smooth, richly aromatic coffee blend for a satisfying everyday cup.',
    'Moong Dal': 'Easy-to-digest split green gram, great for a light khichdi, dal, or savory snacks.',
    'Chana Dal': 'Split chickpeas with a nutty bite, ideal for dal, sundal, or festive sweets.',
    # Electronics
    'Wireless Mouse': 'An ergonomic wireless mouse with precise tracking and a long-lasting battery, built for everyday productivity.',
    'Bluetooth Headphones': 'Over-ear Bluetooth headphones with rich bass and all-day comfort for music, calls, and commutes.',
    'USB-C Cable': 'A durable, fast-charging USB-C cable built to survive daily wear and tear.',
    'Power Bank': 'A high-capacity power bank that keeps your phone and earbuds topped up on the go.',
    'Smartwatch': 'A feature-packed smartwatch with fitness tracking, smart notifications, and a vibrant always-on display.',
    'Laptop Stand': 'An adjustable, sturdy laptop stand that improves posture and keeps your laptop running cool.',
    'Wireless Keyboard': 'A responsive wireless keyboard with quiet keys, built for long typing sessions.',
    'Portable Speaker': 'A compact Bluetooth speaker with surprisingly big, room-filling sound, indoors or out.',
    'LED Monitor': 'A crisp, eye-friendly LED monitor sized right for work, study, or weekend binge-watching.',
    'Webcam': 'A sharp HD webcam with a built-in mic, ready for video calls, classes, and streaming.',
    # Clothing
    'Cotton T-Shirt': 'A breathable, 100% cotton t-shirt with a relaxed everyday fit — a wardrobe essential.',
    'Slim Fit Jeans': 'Stretchable slim-fit jeans that hold their shape wear after wear, wash after wash.',
    'Pullover Hoodie': 'A cozy, fleece-lined pullover hoodie, perfect for layering on cooler days.',
    'Denim Jacket': 'A classic denim jacket that pairs effortlessly with almost anything already in your closet.',
    'Printed Saree': 'An elegant printed saree with a soft, easy drape, suited for festive occasions and everyday wear alike.',
    'Embroidered Kurta': 'A finely embroidered kurta that blends traditional craftsmanship with everyday comfort.',
    'Cargo Shorts': 'Multi-pocket cargo shorts built for warm-weather comfort and everyday utility.',
    'Wool Sweater': 'A warm wool-blend sweater that keeps the chill away without weighing you down.',
    'A-Line Dress': 'A flattering A-line dress designed for effortless, all-day comfort and movement.',
    'Baseball Cap': 'An adjustable baseball cap with a curved brim for everyday sun protection and easy style.',
    # Food
    'Potato Chips': 'Crispy, perfectly salted potato chips sliced thin for a satisfying crunch — a snack-time favorite.',
    'Chocolate Bar': 'A rich, creamy chocolate bar made for that quick, well-deserved sweet craving.',
    'Instant Noodles': 'Quick-cooking instant noodles with a flavorful masala twist, ready to eat in minutes.',
    'Glucose Biscuits': 'Light, crunchy glucose biscuits — a classic teatime companion for the whole family.',
    'Soft Drink': 'A chilled, fizzy soft drink that pairs well with any meal, snack, or movie night.',
    'Frozen Pizza': 'An oven-ready frozen pizza generously loaded with toppings, ready in under 15 minutes.',
    'Vanilla Ice Cream': 'Creamy, classic vanilla ice cream made for sundaes, milkshakes, or straight from the tub.',
    'Granola Bar': 'A wholesome granola bar packed with oats and nuts for an on-the-go energy boost.',
    'Mixed Fruit Juice': 'A refreshing blend of real fruit juices with no added preservatives.',
    'Mango Pickle': 'Tangy, spicy mango pickle made the traditional way to liven up any meal.',
}


def _build_description(base, variant, brand, category_slug):
    """Combines the base item's descriptive sentence with a brand/variant-specific
    closing line, tailored to how that category's "variant" concept reads
    (pack size for groceries/food, edition for electronics, fit size for clothing)."""
    opening = BASE_ITEM_DESCRIPTIONS.get(base, f'A quality {base.lower()} pick for everyday ShopAll shoppers.')

    if category_slug in ('groceries', 'food'):
        closing = f'This {variant} pack from {brand} is a ShopAll favorite, chosen for freshness, value, and fast delivery.'
    elif category_slug == 'electronics':
        closing = f'This {brand} {variant} edition pairs dependable build quality with everyday convenience.'
    else:  # clothing
        closing = f'Available in size {variant} from {brand}, true to size and built to last wash after wash.'

    return f'{opening} {closing}'


CUSTOMER_FIRST_NAMES = [
    'Aarav', 'Vivaan', 'Aditya', 'Ishaan', 'Diya', 'Ananya', 'Saanvi', 'Myra',
    'Kabir', 'Reyansh', 'Anika', 'Priya', 'Rohan', 'Neha', 'Karthik', 'Sneha',
]
CUSTOMER_LAST_NAMES = [
    'Sharma', 'Verma', 'Iyer', 'Nair', 'Gupta', 'Reddy', 'Patel', 'Singh',
]

CUSTOMER_PASSWORD = 'Customer@123'
ADMIN_PASSWORD = 'Admin@123'
MANAGER_PASSWORD = 'Manager@123'
SUPER_ADMIN_PASSWORD = 'SuperAdmin@123'


class Command(BaseCommand):
    help = 'Seeds demo categories, 50 products per category, discount codes, and demo users (admin/manager/customers).'

    def handle(self, *args, **options):
        random.seed(42)

        categories = self._seed_categories()
        self._seed_products(categories)
        self._seed_discounts()
        self._seed_users()

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))

    def _seed_categories(self):
        categories = {}
        for index, (name, slug, icon) in enumerate(CATEGORY_DEFS):
            category, _ = Category.objects.get_or_create(
                slug=slug, defaults={'name': name, 'icon': icon, 'sort_order': index},
            )
            categories[slug] = category
        self.stdout.write(f'Categories: {len(categories)}')
        return categories

    def _seed_products(self, categories):
        created = 0
        updated = 0
        for slug, template in PRODUCT_TEMPLATES.items():
            category = categories[slug]
            for base_index, base in enumerate(template['bases']):
                for variant_index, variant in enumerate(template['variants']):
                    name = f'{base} {variant}'
                    existing = Product.objects.filter(name=name, category=category).first()

                    if existing:
                        description = _build_description(base, variant, existing.brand, slug)
                        if existing.description != description:
                            existing.description = description
                            existing.save(update_fields=['description'])
                            updated += 1
                        continue

                    price = round(template['base_price'] * (1 + 0.4 * variant_index) * random.uniform(0.9, 1.3), 2)
                    has_discount = random.random() < 0.4
                    original_price = round(price * random.uniform(1.1, 1.3), 2) if has_discount else None
                    stock = random.randint(0, 150)
                    brand = random.choice(template['brand_pool'])

                    Product.objects.create(
                        name=name,
                        slug=generate_unique_slug(name),
                        description=_build_description(base, variant, brand, slug),
                        price=price,
                        original_price=original_price,
                        stock=stock,
                        sku=f'{slug.upper()}-{base_index + 1:02d}{variant_index + 1:02d}',
                        unit=template['unit'],
                        brand=brand,
                        tags=[base.lower(), slug, brand.lower()],
                        is_featured=random.random() < 0.08,
                        category=category,
                    )
                    created += 1
        self.stdout.write(f'Products created this run: {created}, descriptions refreshed: {updated} (target: 50 per category)')

    def _seed_discounts(self):
        defs = [
            ('WELCOME10', 'percentage', 10, 100, None, None),
            ('FLAT50', 'flat', 50, 200, 500, None),
            ('SAVE20', 'percentage', 20, 500, 100, timezone.now() + timedelta(days=90)),
        ]
        for code, dtype, value, min_order, max_uses, expires_at in defs:
            Discount.objects.get_or_create(
                code=code,
                defaults={
                    'description': f'{value}{"%" if dtype == "percentage" else " Rs."} off',
                    'discount_type': dtype,
                    'discount_value': value,
                    'min_order_value': min_order,
                    'max_uses': max_uses,
                    'expires_at': expires_at,
                },
            )
        self.stdout.write(f'Discount codes: {len(defs)}')

    def _seed_users(self):
        admins = [
            ('super@shopall.com', 'Super Admin', SUPER_ADMIN_PASSWORD, ROLE_SUPER_ADMIN, '9000000001'),
            ('admin@shopall.com', 'Store Admin', ADMIN_PASSWORD, ROLE_ADMIN, '9000000002'),
            ('manager@shopall.com', 'Ops Manager', MANAGER_PASSWORD, ROLE_MANAGER, '9000000003'),
        ]
        for email, full_name, password, role, phone in admins:
            if not User.objects.filter(email=email).exists():
                User.objects.create_user(
                    email=email, full_name=full_name, password=password,
                    role=role, phone=phone, is_verified=True,
                )

        customer_count = 10
        for i in range(1, customer_count + 1):
            email = f'customer{i}@shopall.com'
            if User.objects.filter(email=email).exists():
                continue
            full_name = f'{random.choice(CUSTOMER_FIRST_NAMES)} {random.choice(CUSTOMER_LAST_NAMES)}'
            phone = f'90000010{i:02d}'
            User.objects.create_user(
                email=email, full_name=full_name, password=CUSTOMER_PASSWORD,
                role=ROLE_CUSTOMER, phone=phone, is_verified=True,
            )

        self.stdout.write(f'Users: {len(admins)} admin-tier + {customer_count} customers')
