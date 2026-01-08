# IRCTC Mini System - Backend API

A railway booking system built with Django REST Framework, featuring JWT authentication, real-time seat availability, and MongoDB-powered analytics.

## Features

- **JWT Authentication**: Secure token-based auth with user and admin roles
- **Train Management**: Search trains by route, admin CRUD operations
- **Smart Booking**: Atomic seat booking with availability validation
- **Analytics Dashboard**: MongoDB-powered API logging and route analytics
- **API Documentation**: Interactive Swagger UI at `/api/docs/`

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Backend Framework** | Django+ Django REST Framework|
| **Authentication** | JWT (djangorestframework-simplejwt) |
| **Primary Database** | MySQL (users, trains, bookings) |
| **Analytics Database** | MongoDB(API logs, analytics) |
| **API Documentation** | drf-spectacular (OpenAPI 3.0) |


## Quick Start

```bash
# 1. Clone and navigate
git clone <repository-url>
cd stepout

# 2. Setup virtual environment
python -m venv .venv
.\.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create databases (MySQL + MongoDB must be running)
# MySQL: CREATE DATABASE irctc_db;

# 5. Configure environment
cp .env.example .env
# Edit .env with your database credentials

# 6. Run migrations
python manage.py migrate

# 7. Create superuser (admin account)
python manage.py createsuperuser
# Follow prompts to enter email, name, and password

# 8. Start server
python manage.py runserver

# 9. Open Swagger UI
# Browser: http://localhost:8000/api/docs/
```

## Prerequisites

- Python 3.8 or higher
- MySQL Server 8.0+ (running)
- MongoDB 4.4+ (running)
- pip package manager

## Detailed Setup

### Step 1: Database Setup

#### MySQL Configuration
```sql
-- Login to MySQL
mysql -u root -p

-- Create database
CREATE DATABASE irctc_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Verify
SHOW DATABASES;
```

#### MongoDB Configuration
```bash
# Windows - Start MongoDB
net start MongoDB

# Linux
sudo systemctl start mongod

# Mac
brew services start mongodb-community

# Verify MongoDB is running
mongosh
# or
mongo
```

### Step 2: Environment Variables

Create `.env` file in project root:

```env
# Django Settings
SECRET_KEY=django-insecure-change-this-in-production-xyz123
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# MySQL Database
DB_NAME=irctc_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306

# MongoDB Configuration
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=irctc_logs
MONGODB_USERNAME=
MONGODB_PASSWORD=

# JWT Settings (optional - has defaults)
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440

# CORS (optional)
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Step 3: Initialize Application

```bash
# Activate virtual environment
.\.venv\Scripts\activate

# Apply database migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser account (admin)
python manage.py createsuperuser
# You will be prompted to enter:
# - Email address
# - Name  
# - Password (enter twice for confirmation)


### Step 4: Access the Application

| Service | URL | Description |
|---------|-----|-------------|
| **Swagger UI** | http://localhost:8000/api/docs/ | Interactive API documentation |
| **Admin Panel** | http://localhost:8000/admin/ | Django admin interface |
| **API Base** | http://localhost:8000/api/ | REST API endpoints |

**Admin Credentials:**
- Use the email and password you created with `createsuperuser` command

---

## API Documentation

### Available Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/register/` | Register new user | No |
| POST | `/api/login/` | Login and get JWT tokens | No |
| GET | `/api/trains/search/` | Search trains by route | Yes |
| POST | `/api/trains/` | Create/Update train | Admin only |
| POST | `/api/bookings/` | Book train seats | Yes |
| GET | `/api/bookings/my/` | Get user's bookings | Yes |
| GET | `/api/analytics/top-routes/` | Get top 5 searched routes | Yes |

### Authentication

All protected endpoints require JWT token in header:
```
Authorization: Bearer <your_access_token>
```

---

## Sample API Calls

### Register a New User

```bash
curl -X POST http://localhost:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": 4,
      "email": "john@example.com",
      "name": "John Doe",
      "role": "USER"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
    }
  }
}
```

### Login

```bash
curl -X POST http://localhost:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": {
      "id": 4,
      "email": "john@example.com",
      "name": "John Doe",
      "role": "USER"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    }
  }
}
```

**Note:** Save the `access` token for subsequent requests!

### Search Trains

```bash
curl -X GET "http://localhost:8000/api/trains/search/?source=Mumbai&destination=Delhi" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 1,
        "train_number": "12345",
        "name": "Rajdhani Express",
        "source": "Mumbai",
        "destination": "Delhi",
        "departure_time": "20:00:00",
        "arrival_time": "08:00:00",
        "total_seats": 500,
        "available_seats": 450
      }
    ]
  }
}
```

### Book Seats

```bash
curl -X POST http://localhost:8000/api/bookings/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "train_id": 1,
    "seats_booked": 2,
    "journey_date": "2026-01-15"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Booking confirmed",
  "data": {
    "id": 1,
    "user_email": "john@example.com",
    "user_name": "John Doe",
    "train": {
      "id": 1,
      "train_number": "12345",
      "name": "Rajdhani Express",
      "source": "Mumbai",
      "destination": "Delhi",
      "available_seats": 448
    },
    "seats_booked": 2,
    "status": "CONFIRMED",
    "journey_date": "2026-01-15",
    "booking_date": "2026-01-09T10:30:00Z"
  }
}
```

### Get My Bookings

```bash
curl -X GET http://localhost:8000/api/bookings/my/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 1,
        "user_email": "john@example.com",
        "user_name": "John Doe",
        "train": {
          "train_number": "12345",
          "name": "Rajdhani Express",
          "source": "Mumbai",
          "destination": "Delhi"
        },
        "seats_booked": 2,
        "status": "CONFIRMED",
        "journey_date": "2026-01-15"
      }
    ]
  }
}
```

### Admin: Create Train

```bash
# First, login as admin
curl -X POST http://localhost:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@irctc.com",
    "password": "Admin123!@#"
  }'

# Then create train with admin token
curl -X POST http://localhost:8000/api/trains/ \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "train_number": "12350",
    "name": "Express Special",
    "source": "Bangalore",
    "destination": "Chennai",
    "departure_time": "08:00:00",
    "arrival_time": "12:00:00",
    "total_seats": 300,
    "available_seats": 300
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Train created successfully",
  "data": {
    "id": 6,
    "train_number": "12350",
    "name": "Express Special",
    "source": "Bangalore",
    "destination": "Chennai",
    "departure_time": "08:00:00",
    "arrival_time": "12:00:00",
    "total_seats": 300,
    "available_seats": 300
  }
}
```

### Get Top Routes Analytics

```bash
curl -X GET http://localhost:8000/api/analytics/top-routes/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "route": {
        "source": "Mumbai",
        "destination": "Delhi"
      },
      "search_count": 45,
      "avg_execution_time": 0.0234,
      "unique_users_count": 12
    },
    {
      "route": {
        "source": "Delhi",
        "destination": "Bangalore"
      },
      "search_count": 32,
      "avg_execution_time": 0.0189,
      "unique_users_count": 8
    }
  ]
}
```

---

## Testing Tools

### Option 1: Swagger UI (Recommended)
1. Start server: `python manage.py runserver`
2. Open: http://localhost:8000/api/docs/
3. Click **"Authorize"** button
4. Enter: `Bearer <your_access_token>`
5. Test endpoints interactively!


### Option 2: cURL (Command Line)
Use the sample cURL commands above directly in your terminal.

---

## Database Structure

### MySQL Tables
```
users          - User accounts (email, password, role)
trains         - Train information (routes, timings, seats)
bookings       - Booking records (user, train, seats)
```

### MongoDB Collections
```
api_logs       - API request logs (endpoint, user, execution time)
```

---


## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| **MySQL connection error** | Check if MySQL is running: `net start MySQL80` |
| **MongoDB connection failed** | Start MongoDB: `net start MongoDB` |
| **Module not found** | Activate venv: `.\.venv\Scripts\activate` |
| **Port 8000 in use** | Use different port: `python manage.py runserver 8001` |
| **401 Unauthorized** | Token expired, login again to get new token |
| **403 Forbidden** | Admin endpoint requires admin role |
| **Migration errors** | Delete migrations folders and run `makemigrations` again |

---

## Project Structure

```
stepout/
├── accounts/           # User authentication & management
├── trains/            # Train search & management
├── bookings/          # Booking operations
├── analytics/         # MongoDB logging & analytics
├── irctc_system/      # Project settings & URLs
├── .env               # Environment variables
├── manage.py          # Django management script
├── requirements.txt   # Python dependencies
├── setup_data.py      # Sample data loader
├── verify_setup.py    # Setup verification
└── README.md          # This file
```

