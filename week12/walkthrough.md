# Week 11 Walkthrough: Testing and Integrations

In this week's progress, we focused on two main areas: **Comprehensive Testing** for the E-Commerce backend and **External API Integration**.

## 1. External Currency API
We implemented a live currency converter using the `exchangerate-api.com`. 
- **Utility `utils.py`**: Created `get_exchange_rate(target_currency, base_currency="USD")` which fetches live rates.
- **REST Endpoint**: Added `@action` on `ProductViewSet` allowing clients to query `GET /api/products/<id>/converted-price/<currency_code>/`. This returns the product's price in the chosen currency based on the live exchange rate.

## 2. Unit Testing Strategy
We created a robust structure under `ecommerce_app/tests/` to modularize tests by Django component:
- `test_models.py`: Verifies `Product` and `CartItem` behaviors, relationships, and custom Image validation logic.
- `test_views.py`: Comprehensive test mapping for `Login`/`Register` API behavior alongside generic API `ProductViewSet` fetching, searching, filtering, uploading. 
- `test_serializers.py`: Ensures JSON output is mapped to models.
- `test_external_api.py`: Implements **mocking** using `unittest.mock.patch` to simulate `requests.get` to `exchangerate-api.com`. This ensures reliable and fast tests without relying on the network status of external services.
- Added a `0003_remove_product_image.py` migration to clean up outdated schemas that were failing `TestCase`'s database creation hooks.

## 3. Results
Running coverage on `ecommerce_app` yields:
```
TOTAL  504  21  96%
```
This is a **96% coverage rating**, thoroughly exceeding the 80% goal metrics.
## 4. Postman Integration 
We added an exported collection: `ecommerce_postman_collection.json` in root directory for seamless integration testing of the backend by QA members.
