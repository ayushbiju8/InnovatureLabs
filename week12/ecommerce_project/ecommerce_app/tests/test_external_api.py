from rest_framework.test import APITestCase, APIClient
from ecommerce_app.models import Product, Category
from unittest.mock import patch
from requests.exceptions import RequestException

class ExternalAPITestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()   # Fake Client
        self.category = Category.objects.create(name='Electronics')
        self.product = Product.objects.create(
            name='Test Product',
            price=100.00,
            category=self.category,
            description='Test Description',
            stock=10
        )

    @patch('ecommerce_app.utils.requests.get')  # mock get
    def test_currency_conversion_success(self, mock_get):
        # Mock successful response
        mock_response = mock_get.return_value  # Creates fake response obj
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "result": "success",
            "base_code": "USD",
            "conversion_rates": {
                "USD": 1.0,
                "EUR": 0.85,
                "INR": 82.5
            }
        }
        
        response = self.client.get(f'/api/products/{self.product.id}/converted-price/EUR/')  # our url call
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['target_currency'], 'EUR')
        self.assertEqual(response.data['exchange_rate'], 0.85)
        self.assertEqual(response.data['converted_price'], 85.0)

    @patch('ecommerce_app.utils.requests.get')
    def test_currency_conversion_invalid_currency(self, mock_get):
        # Mock successful response but currency not in list
        mock_response = mock_get.return_value
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "result": "success",
            "conversion_rates": {
                "USD": 1.0
            }
        }
        
        response = self.client.get(f'/api/products/{self.product.id}/converted-price/XYZ/')
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.data)

    @patch('ecommerce_app.utils.requests.get')
    def test_currency_conversion_api_error(self, mock_get):
        # Mock request exception
        mock_get.side_effect = RequestException("Connection timeout")  # When requests.get() is called → throw error
        
        response = self.client.get(f'/api/products/{self.product.id}/converted-price/EUR/')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data['error'], "Service temporarily unavailable.")

    def test_same_base_currency(self):
        # If converting USD to USD, it should not call requests
        response = self.client.get(f'/api/products/{self.product.id}/converted-price/USD/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['exchange_rate'], 1.0)
        self.assertEqual(response.data['converted_price'], 100.0)
