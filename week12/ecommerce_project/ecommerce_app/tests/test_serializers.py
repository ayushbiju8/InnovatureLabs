from django.test import TestCase
from ecommerce_app.serializers import (
    RegisterSerializer, LoginSerializer, ProductSerializer, 
    CategorySerializer, CartSerializer, CartItemSerializer
)
from ecommerce_app.models import Product, Category, Cart, CartItem
from django.contrib.auth.models import User

class SerializersTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.category = Category.objects.create(name='Books')
        self.product = Product.objects.create(
            name='Django Book',
            price=29.99,
            category=self.category,
            description='A book about Django',
            stock=50
        )
        self.cart = Cart.objects.create(user=self.user)
        self.cart_item = CartItem.objects.create(cart=self.cart, product=self.product, quantity=1)

    def test_register_serializer(self):
        data = {'username': 'newuser', 'password': 'password123'}
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_login_serializer(self):
        data = {'username': 'testuser', 'password': 'password123'}
        serializer = LoginSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_product_serializer(self):
        serializer = ProductSerializer(instance=self.product)
        data = serializer.data
        self.assertEqual(data['name'], 'Django Book')
        self.assertEqual(data['category'], 'Books') # StringRelatedField

    def test_category_serializer(self):
        serializer = CategorySerializer(instance=self.category)
        data = serializer.data
        self.assertEqual(data['name'], 'Books')

    def test_cart_item_serializer(self):
        serializer = CartItemSerializer(instance=self.cart_item)
        data = serializer.data
        self.assertEqual(data['product'], 'Django Book')

    def test_register_serializer_save(self):
        data = {'username': 'newnewtest', 'password': 'password123'}
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertIsNotNone(user)
        self.assertEqual(user.username, 'newnewtest')
        self.assertTrue(user.check_password('password123'))
    def test_register_serializer_invalid_data(self):
        data = {'username': '', 'password': ''}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)
        self.assertIn('password', serializer.errors)

    def test_product_serializer_invalid_price(self):
        data = {
            'name': 'Negative Book',
            'price': -5.00,
            'category': self.category.id,
            'description': 'test',
            'stock': 10
        }
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid(), "Negative price should be invalid")

    def test_product_serializer_missing_category(self):
        data = {
            'name': 'No Category Book',
            'price': 10.00,
            'description': 'test',
            'stock': 10
        }
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid(), "Missing category should be invalid")

    def test_cart_item_serializer_invalid_quantity(self):
        data = {
            'product': self.product.id,
            'quantity': 0
        }
        serializer = CartItemSerializer(data=data)
        self.assertFalse(serializer.is_valid(), "Invalid quantity (0) should fail")

    def test_cart_item_serializer_save(self):
        data = {
            'product': self.product.id,
            'quantity': 2
        }
        serializer = CartItemSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        cart_item = serializer.save(cart=self.cart)
        self.assertEqual(cart_item.quantity, 2)
        self.assertEqual(cart_item.product.id, self.product.id)

    def test_product_serializer_write(self):
        data = {
            'name': 'New Written Product',
            'price': 15.99,
            'category': self.category.id,
            'description': 'description here',
            'stock': 20
        }
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        product = serializer.save()
        self.assertEqual(product.name, 'New Written Product')
