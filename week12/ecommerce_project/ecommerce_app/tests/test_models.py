from django.test import TestCase
from django.contrib.auth.models import User
from ecommerce_app.models import Category, Product, Cart, CartItem, ProductImage
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

class ModelTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword123')
        self.category = Category.objects.create(name='Electronics')
        self.product = Product.objects.create(
            name='Test Product',
            price=10.99,
            category=self.category,
            description='Test Description',
            stock=100
        )
        self.cart = Cart.objects.create(user=self.user)

    def test_category_creation(self):
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(str(self.category), 'Electronics')

    def test_product_creation(self):
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(str(self.product), 'Test Product')
        self.assertEqual(self.product.price, 10.99)
        self.assertEqual(self.product.category.name, 'Electronics')

    def test_cart_creation(self):
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(self.cart.user.username, 'testuser')

    def test_cart_item_creation(self):
        cart_item = CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)
        self.assertEqual(CartItem.objects.count(), 1)
        self.assertEqual(cart_item.cart, self.cart)
        self.assertEqual(cart_item.product, self.product)
        self.assertEqual(cart_item.quantity, 2)

    def test_cart_item_validation(self):
        # test that quantity below 1 triggers validation error
        cart_item = CartItem(cart=self.cart, product=self.product, quantity=0)
        with self.assertRaises(ValidationError):
            cart_item.full_clean()   # Django doesnt automatically validate on save
            
        # test that negative quantity triggers validation error
        cart_item_neg = CartItem(cart=self.cart, product=self.product, quantity=-5)
        with self.assertRaises(ValidationError):
            cart_item_neg.full_clean()
        
        # test that quantity above 99 triggers validation error
        cart_item2 = CartItem(cart=self.cart, product=self.product, quantity=100)
        with self.assertRaises(ValidationError):
            cart_item2.full_clean()

    def test_cart_item_stock_validation(self):
        self.product.stock = 5
        self.product.save()
        cart_item = CartItem(cart=self.cart, product=self.product, quantity=6)
        with self.assertRaises(ValidationError):
            cart_item.full_clean()

    def test_product_image_invalid_extension(self):
        invalid_image = SimpleUploadedFile("test.txt", b"file_content", content_type="text/plain")
        image = ProductImage(product=self.product, image=invalid_image)
        with self.assertRaises(ValidationError):
            image.full_clean()

    def test_product_image_large_file(self):
        large_content = b"0" * (5 * 1024 * 1024 + 1)
        large_image = SimpleUploadedFile("large.jpg", large_content, content_type="image/jpeg")
        product_image = ProductImage(product=self.product, image=large_image)
        with self.assertRaises(ValidationError):
            product_image.full_clean()

    def test_product_image_valid(self):
        # Create a small valid mock image
        import io
        from PIL import Image
        file = io.BytesIO()
        image = Image.new('RGB', (100, 100), color = 'red')
        image.save(file, 'jpeg')
        file.name = 'test.jpg'
        file.seek(0)
        
        valid_image = SimpleUploadedFile("test.jpg", file.read(), content_type="image/jpeg")
        product_image = ProductImage(product=self.product, image=valid_image)
        product_image.save()
        self.assertIsNotNone(product_image.id)
        # Validation of thumbnail logic
        self.assertTrue(product_image.thumbnail.name.endswith('.jpg'))
