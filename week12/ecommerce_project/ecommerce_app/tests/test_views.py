from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from django.contrib.auth.models import User
from ecommerce_app.models import Category, Product, Cart, CartItem
from rest_framework import status
import io
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile

class ViewsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='TestPassword123!')
        self.client = APIClient()
        self.category = Category.objects.create(name='Electronics')
        self.product = Product.objects.create(
            name='Test Product',
            price=10.99,
            category=self.category,
            description='Test Description',
            stock=100
        )
        
    def get_token(self):
        response = self.client.post('/api/login/', {'username': 'testuser', 'password': 'TestPassword123!'})
        return response.data['access']

    def test_register_success(self):
        data = {'username': 'newuser', 'password': 'NewPassword123!'}
        response = self.client.post('/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_invalid_password(self):
        data = {'username': 'newuser', 'password': 'password'}
        response = self.client.post('/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Test password missing uppercase
        data = {'username': 'newuser', 'password': 'newpassword123!'}
        response = self.client.post('/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Test password missing special char
        data = {'username': 'newuser', 'password': 'Newpassword123'}
        response = self.client.post('/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_username(self):
        data = {'username': 'testuser', 'password': 'TestPassword123!'}
        response = self.client.post('/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        data = {'username': 'testuser', 'password': 'TestPassword123!'}
        response = self.client.post('/api/login/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_login_invalid(self):
        data = {'username': 'testuser', 'password': 'wrongpassword'}
        response = self.client.post('/api/login/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_product_list(self):
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_product_search(self):
        response = self.client.get('/api/products/?search=Test')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        response = self.client.get('/api/products/?search=Unknown')
        self.assertEqual(len(response.data['results']), 0)

    def test_product_filter(self):
        response = self.client.get('/api/products/?min_price=5&max_price=20')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        response = self.client.get(f'/api/products/?category={self.category.id}')
        self.assertEqual(len(response.data['results']), 1)

    def test_upload_images_no_images(self):
        response = self.client.post(f'/api/products/{self.product.id}/upload-images/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_upload_images_valid(self):
        file = io.BytesIO()
        image = Image.new('RGB', (100, 100), color = 'red')
        image.save(file, 'jpeg')
        file.name = 'test.jpg'
        file.seek(0)
        
        valid_image = SimpleUploadedFile("test.jpg", file.read(), content_type="image/jpeg")
        
        response = self.client.post(f'/api/products/{self.product.id}/upload-images/', {'images': valid_image}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.product.images.count(), 1)

    def test_cart_items_unauthenticated(self):
        response = self.client.get('/api/cartitems/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_cart_item_create_and_list(self):
        token = self.get_token()
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + token)
        
        response = self.client.post('/api/cartitems/', {'product': self.product.id, 'quantity': 2})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        response = self.client.get('/api/cartitems/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
