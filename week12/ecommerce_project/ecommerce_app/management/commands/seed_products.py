from django.core.management.base import BaseCommand
from ecommerce_app.models import Category, Product


class Command(BaseCommand):
    help = 'Seed the database with 10 sample products across various categories'

    def handle(self, *args, **kwargs):
        # Create categories
        category_names = ['Electronics', 'Clothing', 'Books', 'Home & Kitchen', 'Sports']
        categories = {}
        for name in category_names:
            cat, _ = Category.objects.get_or_create(name=name)
            categories[name] = cat
            self.stdout.write(f'  Category ready: {name}')

        # Define 10 sample products
        products = [
            {
                'name': 'Wireless Bluetooth Headphones',
                'price': 49.99,
                'category': categories['Electronics'],
                'image': 'images/headphones.jpg',
                'description': 'Over-ear noise-cancelling wireless headphones with 30-hour battery life.',
                'stock': 20,
            },
            {
                'name': 'USB-C Fast Charger',
                'price': 19.99,
                'category': categories['Electronics'],
                'image': 'images/charger.jpg',
                'description': '65W USB-C GaN fast charger compatible with laptops and smartphones.',
                'stock': 50,
            },
            {
                'name': 'Men\'s Running Shoes',
                'price': 79.99,
                'category': categories['Sports'],
                'image': 'images/running_shoes.jpg',
                'description': 'Lightweight and breathable running shoes with cushioned sole.',
                'stock': 30,
            },
            {
                'name': 'Yoga Mat',
                'price': 24.99,
                'category': categories['Sports'],
                'image': 'images/yoga_mat.jpg',
                'description': 'Non-slip 6mm thick eco-friendly yoga mat, 183cm x 61cm.',
                'stock': 40,
            },
            {
                'name': 'Classic White T-Shirt',
                'price': 14.99,
                'category': categories['Clothing'],
                'image': 'images/tshirt.jpg',
                'description': '100% cotton unisex crew-neck t-shirt, available in all sizes.',
                'stock': 100,
            },
            {
                'name': 'Denim Jacket',
                'price': 59.99,
                'category': categories['Clothing'],
                'image': 'images/denim_jacket.jpg',
                'description': 'Slim-fit denim jacket with button closure and chest pockets.',
                'stock': 25,
            },
            {
                'name': 'Python Programming Book',
                'price': 34.99,
                'category': categories['Books'],
                'image': 'images/python_book.jpg',
                'description': 'Comprehensive guide to Python 3 for beginners and intermediate developers.',
                'stock': 15,
            },
            {
                'name': 'The Art of War',
                'price': 9.99,
                'category': categories['Books'],
                'image': 'images/art_of_war.jpg',
                'description': 'Ancient Chinese military treatise attributed to Sun Tzu.',
                'stock': 60,
            },
            {
                'name': 'Stainless Steel Water Bottle',
                'price': 22.99,
                'category': categories['Home & Kitchen'],
                'image': 'images/water_bottle.jpg',
                'description': '1-litre double-wall insulated water bottle, keeps drinks cold for 24 hours.',
                'stock': 80,
            },
            {
                'name': 'Non-Stick Frying Pan',
                'price': 39.99,
                'category': categories['Home & Kitchen'],
                'image': 'images/frying_pan.jpg',
                'description': '28cm ceramic-coated non-stick frying pan, oven-safe up to 200°C.',
                'stock': 35,
            },
        ]

        created = 0
        for data in products:
            _, made = Product.objects.get_or_create(
                name=data['name'],
                defaults=data,
            )
            if made:
                created += 1
                self.stdout.write(f'  Created product: {data["name"]}')
            else:
                self.stdout.write(f'  Already exists: {data["name"]}')

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! {created} new product(s) created, {len(products) - created} already existed.'
        ))
