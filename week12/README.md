# Week 11 — E-Commerce REST API

A Django REST Framework project implementing a full-featured e-commerce backend with JWT authentication, product browsing with filtering & pagination, and a per-user shopping cart.

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Data Models](#data-models)
- [Installation & Setup](#installation--setup)
- [Running the Server](#running-the-server)
- [Seeding Sample Data](#seeding-sample-data)
- [API Endpoints](#api-endpoints)
  - [Authentication](#authentication)
  - [Products](#products)
  - [Cart](#cart)
- [Filtering & Pagination](#filtering--pagination)
- [Password Requirements](#password-requirements)
- [Postman Testing Guide](#postman-testing-guide)

---

## Features

| Feature | Details |
|---|---|
| **JWT Authentication** | Register & login with access/refresh tokens via `djangorestframework-simplejwt` |
| **Product Browsing** | List, retrieve, create, update, and delete products |
| **Search & Filtering** | Filter products by keyword, price range, or category |
| **Pagination** | Products paginated — 5 per page |
| **Shopping Cart** | Per-user cart; add, view, update, and remove cart items |
| **Strong Password Validation** | Custom regex-based password rules enforced on registration |
| **Seed Command** | Management command to populate the DB with 10 sample products |

---

## Project Structure

```
week11/
├── venv/                          # Virtual environment
└── ecommerce_project/
    ├── manage.py
    ├── db.sqlite3
    ├── ecommerce_project/
    │   ├── settings.py            # JWT + pagination config
    │   └── urls.py
    └── ecommerce_app/
        ├── models.py              # Category, Product, Cart, CartItem
        ├── serializers.py         # All serializers
        ├── views.py               # RegisterView, LoginView, ProductViewSet, CartItemViewSet
        ├── urls.py                # Router + auth routes
        └── management/
            └── commands/
                └── seed_products.py  # Seed command
```

---

## Data Models

### `Category`
| Field | Type |
|---|---|
| `id` | Auto PK |
| `name` | CharField (max 100) |
| `created_at` | DateTimeField |
| `updated_at` | DateTimeField |

### `Product`
| Field | Type | Notes |
|---|---|---|
| `id` | Auto PK | |
| `name` | CharField (max 100) | |
| `price` | DecimalField | Up to 10 digits, 2 decimal places |
| `category` | ForeignKey → Category | Cascade delete |
| `image` | ImageField | Uploaded to `images/` |
| `description` | TextField | |
| `stock` | IntegerField | Default 0 |
| `created_at` | DateTimeField | |
| `updated_at` | DateTimeField | |

### `Cart`
| Field | Type | Notes |
|---|---|---|
| `id` | Auto PK | |
| `user` | ForeignKey → User | One cart per user (via `get_or_create`) |

### `CartItem`
| Field | Type | Notes |
|---|---|---|
| `id` | Auto PK | |
| `cart` | ForeignKey → Cart | |
| `product` | ForeignKey → Product | |
| `quantity` | IntegerField | Min: 1, Max: 99 |

---

## Installation & Setup

### 1. Activate the virtual environment

```bash
# From the week11/ directory
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
```

### 2. Install dependencies

```bash
pip install django djangorestframework djangorestframework-simplejwt pillow
```

### 3. Apply migrations

```bash
cd ecommerce_project
python manage.py migrate
```

### 4. Create a superuser (optional, for Django Admin)

```bash
python manage.py createsuperuser
```

---

## Running the Server

```bash
python manage.py runserver
```

Server starts at: **http://127.0.0.1:8000/**

---

## Seeding Sample Data

Populate the database with 10 products across 5 categories:

```bash
python manage.py seed_products
```

**Categories created:** Electronics, Clothing, Books, Home & Kitchen, Sports

**Products created:**
| Product | Category | Price |
|---|---|---|
| Wireless Bluetooth Headphones | Electronics | $49.99 |
| USB-C Fast Charger | Electronics | $19.99 |
| Men's Running Shoes | Sports | $79.99 |
| Yoga Mat | Sports | $24.99 |
| Classic White T-Shirt | Clothing | $14.99 |
| Denim Jacket | Clothing | $59.99 |
| Python Programming Book | Books | $34.99 |
| The Art of War | Books | $9.99 |
| Stainless Steel Water Bottle | Home & Kitchen | $22.99 |
| Non-Stick Frying Pan | Home & Kitchen | $39.99 |

> The command is **idempotent** — safe to run multiple times. It uses `get_or_create` and will not create duplicates.

---

## API Endpoints

Base URL: `http://127.0.0.1:8000/api/`

### Authentication

#### `POST /api/register/`
Register a new user.

**Request body:**
```json
{
  "username": "john",
  "password": "Secret@123"
}
```

**Success (201):**
```json
{
  "message": "User created successfully"
}
```

**Error (400) — examples:**
```json
{ "error": "Username already exists" }
{ "error": "Password must contain at least one special character" }
```

---

#### `POST /api/login/`
Login and receive JWT tokens.

**Request body:**
```json
{
  "username": "john",
  "password": "Secret@123"
}
```

**Success (200):**
```json
{
  "access": "<access_token>",
  "refresh": "<refresh_token>"
}
```

**Error (400):**
```json
{ "error": "Invalid credentials" }
```

> Use the `access` token as a **Bearer Token** in the `Authorization` header for protected routes:
> ```
> Authorization: Bearer <access_token>
> ```

---

### Products

All product endpoints are **public** (no authentication required).

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/products/` | List all products (paginated) |
| `GET` | `/api/products/{id}/` | Retrieve a single product |
| `POST` | `/api/products/` | Create a new product |
| `PUT` | `/api/products/{id}/` | Full update a product |
| `PATCH` | `/api/products/{id}/` | Partial update a product |
| `DELETE` | `/api/products/{id}/` | Delete a product |

**Sample product response:**
```json
{
  "id": 1,
  "name": "Wireless Bluetooth Headphones",
  "price": "49.99",
  "category": "Electronics",
  "image": "/media/images/headphones.jpg",
  "description": "Over-ear noise-cancelling wireless headphones.",
  "stock": 20
}
```

---

### Cart

All cart endpoints **require authentication** (`Authorization: Bearer <token>`).

Each user has exactly one cart. Items are scoped to the logged-in user automatically.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/cartitems/` | List items in your cart |
| `POST` | `/api/cartitems/` | Add a product to your cart |
| `GET` | `/api/cartitems/{id}/` | Retrieve a specific cart item |
| `PUT` | `/api/cartitems/{id}/` | Update quantity of a cart item |
| `PATCH` | `/api/cartitems/{id}/` | Partially update a cart item |
| `DELETE` | `/api/cartitems/{id}/` | Remove an item from your cart |

**Add to cart — request body:**
```json
{
  "product": 1,
  "quantity": 2
}
```

**Cart item response:**
```json
{
  "id": 1,
  "product": "Wireless Bluetooth Headphones",
  "quantity": 2
}
```

> Attempting to access `/api/cartitems/` without a valid token returns **401 Unauthorized**.

---

## Filtering & Pagination

### Product Filtering

Combine any of these query parameters on `GET /api/products/`:

| Parameter | Type | Description | Example |
|---|---|---|---|
| `search` | string | Search name & description (case-insensitive) | `?search=headphones` |
| `min_price` | number | Minimum price (inclusive) | `?min_price=20` |
| `max_price` | number | Maximum price (inclusive) | `?max_price=50` |
| `category` | integer | Filter by category ID | `?category=1` |

**Combined example:**
```
GET /api/products/?search=shoe&min_price=30&max_price=100
```

### Pagination

Products are returned 5 per page.

| Parameter | Description |
|---|---|
| `?page=1` | First page (default) |
| `?page=2` | Second page |

**Paginated response shape:**
```json
{
  "count": 10,
  "next": "http://127.0.0.1:8000/api/products/?page=2",
  "previous": null,
  "results": [ ... ]
}
```

---

## Password Requirements

Passwords must satisfy **all** of the following:

| Rule | Requirement |
|---|---|
| Length | At least 8 characters |
| Uppercase | At least one uppercase letter `[A-Z]` |
| Lowercase | At least one lowercase letter `[a-z]` |
| Digit | At least one digit `[0-9]` |
| Special character | At least one of `@ $ ! % * ? &` |

**Valid example:** `Secret@123`

---

## Postman Testing Guide

### Step 1 — Register a user
- `POST /api/register/`  
- Body (JSON): `{ "username": "testuser", "password": "Test@1234" }`

### Step 2 — Login
- `POST /api/login/`  
- Body (JSON): `{ "username": "testuser", "password": "Test@1234" }`  
- Copy the `access` token from the response.

### Step 3 — Authenticate in Postman
- In any protected request, go to **Authorization** tab  
- Type: **Bearer Token**  
- Paste the `access` token

### Step 4 — Browse products (no auth needed)
- `GET /api/products/` → all products, paginated  
- `GET /api/products/?search=book` → search  
- `GET /api/products/?min_price=10&max_price=40` → price range  
- `GET /api/products/?page=2` → second page  

### Step 5 — Manage cart (auth required)
- `POST /api/cartitems/` with `{ "product": 1, "quantity": 2 }`  
- `GET /api/cartitems/` → view your cart  
- `PATCH /api/cartitems/1/` with `{ "quantity": 5 }` → update quantity  
- `DELETE /api/cartitems/1/` → remove item  


# Week 11 Update: Testing & Currency Integration

## 1. External Currency API Integration
We integrated a real-time currency conversion feature utilizing `exchangerate-api.com`.

**Code Added**:
- `utils.py`: Contains `get_exchange_rate(target_currency, base_currency="USD")` that fetches data using Python's `requests` library. It includes error boundaries and timeouts.
- `views.py`: Extended the `ProductViewSet` with a `@action` endpoint named `converted-price/<currency>`. This allows customers to view product prices in alternative currencies dynamically.

## 2. Comprehensive Test Coverage
To guarantee code reliability and security, we refactored tests via the Django `TestCase` and `APITestCase` suite, reaching **96% Code Coverage**.

**Code Added (`tests/` directory)**:
- `test_models.py`: Validates attributes, model validators, and boundary edge cases.
- `test_views.py`: Checks standard and protected REST views.
- `test_serializers.py`: Validates mapping formats.
- `test_external_api.py`: Implements *Mocking* using `unittest.mock.patch` for `requests.get`, simulating custom responses without impacting API quotas.
- Cleaned up unapplied migrations to fix `NOT NULL constraint failed`.

## 3. Automated Postman Collection
Included `ecommerce_postman_collection.json` capturing the full application logic workflow for robust API endpoint tests.
