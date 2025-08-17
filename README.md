# ALX Travel App Backend

## Chapa Payment Integration

This project integrates the [Chapa API](https://developer.chapa.co/) for secure payment processing. Users can make bookings and complete payments using Chapa.

### Setup

1. **Chapa API Credentials**
   - Create a Chapa account and obtain your API key.
   - Store your API key as an environment variable:
     - `CHAPA_SECRET_KEY=your_chapa_secret_key`

2. **Payment Model**
   - The `Payment` model in `listings/models.py` stores payment information: booking reference, amount, transaction ID, and status.

3. **API Endpoints**
   - `POST /payments/initiate/` — Initiate a payment. Returns a Chapa checkout URL and transaction ID.
   - `POST /payments/verify/` — Verify payment status after user completes payment.

4. **Payment Workflow**
   - When a booking is created, initiate payment and provide the user with the Chapa checkout link.
   - On successful payment, the status is updated to `Completed` and a confirmation email is sent (Celery task integration recommended).
   - Failed or incomplete payments are marked as `Failed`.

5. **Testing**
   - Use Chapa’s sandbox environment for testing payment initiation and verification.

### Example Request

**Initiate Payment:**
```json
POST /payments/initiate/
{
  "amount": "100.00",
  "booking_reference": "BOOK12345",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "currency": "ETB"
}
```

**Verify Payment:**
```json
POST /payments/verify/
{
  "transaction_id": "BOOK12345",
  "booking_reference": "BOOK12345"
}
```

See `listings/views.py` for implementation details.

The ALX Travel App is a Django-based backend for a travel listing platform, designed with industry best practices for scalability, maintainability, and team collaboration.

## Features

- **RESTful API** built with Django REST Framework
- **Comprehensive Documentation** with Swagger UI and ReDoc
- **Secure Authentication** (Session-based)
- **Data Validation** with DRF serializers
- **Versioned API** (v1)
- **Filtering & Search** for listings and bookings
- **MySQL Database** for production
- **Environment-based** configuration
- **CORS Support** for cross-domain requests

## Table of Contents

- [ALX Travel App Backend](#alx-travel-app-backend)
  - [Features](#features)
  - [Table of Contents](#table-of-contents)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [API Documentation](#api-documentation)
    - [Interactive Documentation](#interactive-documentation)
    - [Authentication](#authentication)
    - [Endpoints](#endpoints)
      - [Listings](#listings)
      - [Bookings](#bookings)
    - [Examples](#examples)
      - [Create a Listing](#create-a-listing)
      - [Create a Booking](#create-a-booking)
      - [Filter Listings](#filter-listings)
  - [Testing](#testing)
    - [Running Tests](#running-tests)
    - [Test Coverage](#test-coverage)
  - [Project Structure](#project-structure)
  - [License](#license)

## Prerequisites

- Python 3.12+
- MySQL 8.0+
- Celery (for async tasks, future development)
- Git

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/alx_travel_app.git
   cd alx_travel_app
   ```
2. **Set up virtual environment**

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Unix/macOS
   source venv/bin/activate
   ```
3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. **Environment Variables**
   Create a `.env` file in the project root:

   ```env
   # Django Settings
   SECRET_KEY='your-secret-key-here'
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1

   # Database
   DB_NAME=alx_travel_db
   DB_USER=alx_user
   DB_PASSWORD=your_secure_password
   DB_HOST=localhost
   DB_PORT=3306

   # Celery (for async tasks)
   CELERY_BROKER_URL=amqp://guest:guest@localhost:5672//
   ```
2. **Database Setup**

   ```sql
   CREATE DATABASE alx_travel_db;
   CREATE USER 'alx_user'@'localhost' IDENTIFIED BY 'your_secure_password';
   GRANT ALL PRIVILEGES ON alx_travel_db.* TO 'alx_user'@'localhost';
   FLUSH PRIVILEGES;
   ```
3. **Run Migrations**

   ```bash
   python manage.py migrate
   ```

## API Documentation

### Interactive Documentation

- **Swagger UI**: [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)
- **ReDoc**: [http://localhost:8000/api/redoc/](http://localhost:8000/api/redoc/)

### Authentication

```http
POST /api/v1/auth/login/
Content-Type: application/json

{
   "username": "your_username",
   "password": "your_password"
}
```

### Endpoints

#### Listings

- `GET /api/v1/listings/` - List all listings
- `POST /api/v1/listings/` - Create new listing
- `GET /api/v1/listings/{id}/` - Get listing details
- `PUT/PATCH /api/v1/listings/{id}/` - Update listing
- `DELETE /api/v1/listings/{id}/` - Delete listing
- `GET /api/v1/listings/{id}/reviews/` - Get reviews for listing

#### Bookings

- `GET /api/v1/bookings/` - List all bookings
- `POST /api/v1/bookings/` - Create new booking
- `GET /api/v1/bookings/{id}/` - Get booking details
- `PUT/PATCH /api/v1/bookings/{id}/` - Update booking
- `DELETE /api/v1/bookings/{id}/` - Delete booking

### Examples

#### Create a Listing

```http
POST /api/v1/listings/
Content-Type: application/json

{
   "title": "Beachfront Villa",
   "description": "Luxury villa with ocean view",
   "price_per_night": "250.00",
   "max_guests": 6
}
```

#### Create a Booking

```http
POST /api/v1/bookings/
Content-Type: application/json

{
   "listing": 1,
   "start_date": "2025-08-15",
   "end_date": "2025-08-22"
}
```

#### Filter Listings

```http
GET /api/v1/listings/?max_price=300
```

## Testing

### Running Tests

```bash
# Run all tests
python manage.py test

# Run a specific test case
python manage.py test listings.tests.ModelTests

# Run a specific test method
python manage.py test listings.tests.ModelTests.test_listing_creation
```

### Test Coverage

```bash
coverage run manage.py test
coverage report
```

## Project Structure

```text
alx_travel_app/
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── manage.py               # Django management script
├── requirements.txt        # Project dependencies
│
├── alx_travel_app/         # Main project package
│   ├── __init__.py
│   ├── settings.py         # Project settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI config
│
└── listings/              # Listings application
    ├── migrations/        # Database migrations
    ├── __init__.py
    ├── admin.py          # Admin configuration
    ├── apps.py           # App configuration
    ├── models.py         # Database models
    ├── serializers.py    # API serializers
    ├── tests.py          # Application tests
    ├── urls.py          # App URL routes
    └── views.py         # API views
```

## License

This project is for educational purpose within the ALX ProDEV program.
