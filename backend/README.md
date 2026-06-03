# Murder Mystery Game E-Commerce Backend

## Overview
A comprehensive FastAPI backend for an e-commerce platform selling murder mystery games. This backend provides complete functionality for user authentication, game management, order processing, payment integration, and PDF access control.

## Architecture

### Technology Stack
- **Framework**: FastAPI
- **Database**: MongoDB (with Motor async driver)
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt
- **Payment Gateway**: Stripe
- **Email Service**: Mocked (ready for SendGrid/Mailgun integration)
- **PDF Storage**: Local file system (ready for AWS S3/DigitalOcean Spaces)

### Database Schema

#### Collections:
1. **users** - User accounts with authentication
2. **roles** - User roles (USER, ADMIN)
3. **games** - Murder mystery games catalog
4. **pdf_files** - PDF file metadata
5. **orders** - Customer orders
6. **order_items** - Individual items in orders
7. **payments** - Payment transactions
8. **pdf_access_logs** - Audit log for PDF downloads

## API Endpoints

### Authentication (`/api/auth`)

#### Register User
```bash
POST /api/auth/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword"
}
```

#### Login
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "securepassword"
}

Response:
{
  "access_token": "eyJhbG...",
  "token_type": "bearer"
}
```

#### Get Current User
```bash
GET /api/auth/me
Authorization: Bearer <token>
```

### Games (`/api/games`)

#### List All Games (Public)
```bash
GET /api/games?skip=0&limit=100
```

#### Get Game Details (Public)
```bash
GET /api/games/{game_id}
```

#### Create Game (Admin Only)
```bash
POST /api/games
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "title": "New Mystery Game",
  "description": "An exciting new mystery...",
  "price": 29.99,
  "cover_image": "https://example.com/image.jpg",
  "pdf_file_key": "optional-file-key"
}
```

#### Update Game (Admin Only)
```bash
PUT /api/games/{game_id}
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "title": "Updated Title",
  "price": 34.99
}
```

#### Delete Game (Admin Only)
```bash
DELETE /api/games/{game_id}
Authorization: Bearer <admin-token>
```

### Orders (`/api/orders`)

#### Create Order
```bash
POST /api/orders
Authorization: Bearer <token>
Content-Type: application/json

{
  "game_ids": ["game-id-1", "game-id-2"]
}
```

#### Get User Orders
```bash
GET /api/orders
Authorization: Bearer <token>
```

#### Get Order Details
```bash
GET /api/orders/{order_id}
Authorization: Bearer <token>
```

### Payments (`/api/payments`)

#### Create Payment Intent
```bash
POST /api/payments/create-intent
Authorization: Bearer <token>
Content-Type: application/json

{
  "order_id": "order-id",
  "gateway": "stripe"
}

Response:
{
  "client_secret": "pi_xxx_secret_xxx",
  "payment_id": "payment-id",
  "amount": 29.99
}
```

#### Confirm Payment
```bash
POST /api/payments/confirm/{payment_id}
Authorization: Bearer <token>
```

#### Webhook (Stripe)
```bash
POST /api/payments/webhook
Stripe-Signature: <signature>
```

### PDF Access (`/api/pdf`)

#### Check PDF Access
```bash
GET /api/pdf/access/{game_id}
Authorization: Bearer <token>

Response:
{
  "has_access": true,
  "game_id": "game-id",
  "game_title": "Game Title"
}
```

#### Download PDF
```bash
GET /api/pdf/download/{game_id}
Authorization: Bearer <token>

# Returns PDF file if user has purchased the game
```

#### Upload PDF (Admin Only)
```bash
POST /api/pdf/upload?game_id=game-id
Authorization: Bearer <admin-token>
Content-Type: multipart/form-data

file: <pdf-file>
```

## Setup & Installation

### Prerequisites
- Python 3.11+
- MongoDB running on localhost:27017
- pip or virtualenv

### Installation Steps

1. **Install Dependencies**
```bash
cd /app/backend
pip install -r requirements.txt
```

2. **Configure Environment Variables**
Edit `/app/backend/.env`:
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="murder_mystery_db"
SECRET_KEY="your-secret-key"
STRIPE_SECRET_KEY="sk_test_your_key"
```

3. **Seed Database**
```bash
cd /app/backend
python scripts/seed.py
```

This creates:
- Admin user: `admin@murdermystery.com` / `admin123`
- Test user: `user@test.com` / `user123`
- 5 sample games

4. **Start Server**
```bash
# Via supervisor (production)
sudo supervisorctl restart backend

# Via uvicorn (development)
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

5. **Access API Documentation**
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Features

### ✅ Authentication & Authorization
- JWT-based authentication
- Role-based access control (USER, ADMIN)
- Secure password hashing with bcrypt
- Protected routes with bearer token

### ✅ Game Management
- Public game listing and details
- Admin-only game creation, update, deletion
- Cover images support
- PDF file linking

### ✅ Order Management
- Multi-item order creation
- Order history per user
- Order status tracking
- Total amount calculation

### ✅ Payment Processing
- Stripe integration
- Payment intent creation
- Webhook handling for payment confirmation
- Automatic order status updates

### ✅ PDF Access Control
- Verify purchase before download
- Secure file serving
- Access logging with IP address
- Admin PDF upload

### ✅ Email Notifications (Mocked)
- Order confirmation emails
- PDF access link emails
- Payment receipt emails
- Ready for SendGrid/Mailgun integration

## Security Features

1. **JWT Authentication** - Secure token-based auth
2. **Password Hashing** - bcrypt with salt
3. **Role-Based Access** - Admin vs User permissions
4. **CORS Protection** - Configurable origins
5. **Input Validation** - Pydantic models
6. **PDF Access Control** - Purchase verification

## Testing

### Manual Testing with cURL

```bash
# 1. Register a new user
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","password":"test123"}'

# 2. Login
TOKEN=$(curl -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}' | jq -r .access_token)

# 3. Get games
curl http://localhost:8001/api/games

# 4. Create an order
GAME_ID="<game-id-from-step-3>"
curl -X POST http://localhost:8001/api/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d "{\"game_ids\":[\"$GAME_ID\"]}"

# 5. Check order
curl http://localhost:8001/api/orders \
  -H "Authorization: Bearer $TOKEN"
```

## File Structure

```
/app/backend/
├── server.py               # Main FastAPI application
├── models.py               # Pydantic models
├── auth.py                 # Authentication utilities
├── database.py             # Database connection
├── dependencies.py         # FastAPI dependencies
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
├── routes/
│   ├── auth_routes.py      # Authentication endpoints
│   ├── game_routes.py      # Game management endpoints
│   ├── order_routes.py     # Order management endpoints
│   ├── payment_routes.py   # Payment endpoints
│   └── pdf_routes.py       # PDF access endpoints
├── services/
│   └── email_service.py    # Email service (mocked)
├── scripts/
│   └── seed.py             # Database seeding script
└── pdf_storage/            # Local PDF file storage
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MONGO_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `DB_NAME` | Database name | `murder_mystery_db` |
| `SECRET_KEY` | JWT secret key | `your-secret-key...` |
| `CORS_ORIGINS` | Allowed CORS origins | `*` |
| `STRIPE_SECRET_KEY` | Stripe API secret key | `sk_test_dummy_key` |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook secret | Empty |
| `EMAIL_PROVIDER` | Email service provider | `mock` |

## Future Enhancements

### Ready for Integration:
1. **AWS S3 / DigitalOcean Spaces** - Replace local PDF storage
2. **SendGrid / Mailgun** - Replace mock email service
3. **PayPal** - Add alternative payment method
4. **Redis** - Add caching layer
5. **Celery** - Add background task processing
6. **Rate Limiting** - Add API rate limiting
7. **Search** - Add game search functionality
8. **Reviews** - Add game reviews and ratings

## Troubleshooting

### Backend not starting
```bash
# Check logs
tail -f /var/log/supervisor/backend.err.log

# Restart backend
sudo supervisorctl restart backend
```

### Database connection issues
```bash
# Verify MongoDB is running
sudo systemctl status mongod

# Test connection
python -c "from motor.motor_asyncio import AsyncIOMotorClient; client = AsyncIOMotorClient('mongodb://localhost:27017'); print('Connected!')"
```

### Authentication issues
- Verify JWT token is included in Authorization header
- Check token expiry (24 hours)
- Ensure SECRET_KEY is consistent

## License
MIT License

## Support
For issues or questions, please refer to the API documentation at `/docs`
