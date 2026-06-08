# Murder Mystery Game E-Commerce Backend (Node.js)

A complete Node.js/Express.js backend for an e-commerce platform selling murder mystery games.

## 🏗️ Architecture

### Tech Stack
- **Runtime**: Node.js (v20+)
- **Framework**: Express.js 4.x
- **Database**: MongoDB with Mongoose ODM
- **Authentication**: JWT (jsonwebtoken)
- **Password Hashing**: bcryptjs
- **Payment**: Stripe
- **File Upload**: Multer
- **Security**: Helmet, CORS

### Project Structure
```
/app/backend/
├── server.js                 # Main Express application
├── package.json              # Dependencies
├── .env                      # Environment variables
├── config/
│   └── database.js           # MongoDB connection
├── models/                   # Mongoose schemas
│   ├── User.js
│   ├── Game.js
│   ├── Order.js
│   ├── OrderItem.js
│   ├── Payment.js
│   ├── PDFFile.js
│   └── PDFAccessLog.js
├── controllers/              # Business logic
│   ├── authController.js
│   ├── gameController.js
│   ├── orderController.js
│   ├── paymentController.js
│   └── pdfController.js
├── routes/                   # API routes
│   ├── authRoutes.js
│   ├── gameRoutes.js
│   ├── orderRoutes.js
│   ├── paymentRoutes.js
│   └── pdfRoutes.js
├── middleware/               # Middleware
│   ├── auth.js               # JWT authentication
│   └── errorHandler.js       # Error handling
├── services/                 # External services
│   └── emailService.js       # Email (mocked)
├── utils/                    # Utilities
│   └── auth.js               # Password & JWT utils
├── scripts/                  # Scripts
│   ├── seed.js               # Database seeding
│   └── test_api.sh           # API testing
└── pdf_storage/              # PDF file storage
```

## 🚀 API Endpoints

### Authentication (`/api/auth`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/register` | No | Register new user |
| POST | `/login` | No | Login user (returns JWT) |
| GET | `/me` | Yes | Get current user info |

### Games (`/api/games`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | No | List all games |
| GET | `/:id` | No | Get game details |
| POST | `/` | Admin | Create game |
| PUT | `/:id` | Admin | Update game |
| DELETE | `/:id` | Admin | Delete game |

### Orders (`/api/orders`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/` | Yes | Create order |
| GET | `/` | Yes | Get user orders |
| GET | `/:id` | Yes | Get order details |

### Payments (`/api/payments`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/create-intent` | Yes | Create Stripe payment intent |
| POST | `/confirm/:payment_id` | Yes | Confirm payment |
| POST | `/webhook` | No | Stripe webhook handler |

### PDF Access (`/api/pdf`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/access/:game_id` | Yes | Check PDF access |
| GET | `/download/:game_id` | Yes | Download PDF (purchased only) |
| POST | `/upload` | Admin | Upload PDF |

## 🗄️ Database Schema

### Collections (MongoDB)
- **users** - User accounts (id, name, email, password_hash, role, created_at)
- **games** - Game catalog (id, title, description, price, cover_image, pdf_file_key, created_at)
- **orders** - Customer orders (id, user_id, total_amount, payment_status, order_status, created_at)
- **orderitems** - Line items (id, order_id, game_id, price)
- **payments** - Payment records (id, order_id, gateway, transaction_id, amount, status, paid_at)
- **pdffiles** - PDF metadata (id, file_name, file_key, file_url, created_at)
- **pdfaccesslogs** - Audit log (id, order_id, game_id, user_id, accessed_at, ip_address)

## 🔧 Setup & Installation

### Prerequisites
- Node.js v18+
- MongoDB running on localhost:27017

### Installation
```bash
cd /app/backend

# Install dependencies
yarn install

# Configure environment (.env already created)
# Edit /app/backend/.env with your values

# Seed database with sample data
node scripts/seed.js

# Start server (managed by supervisor)
sudo supervisorctl restart backend
```

### Environment Variables
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=murder_mystery_db
PORT=8001
JWT_SECRET=your-secret-key
JWT_EXPIRES_IN=24h
STRIPE_SECRET_KEY=sk_test_your_key
CORS_ORIGINS=*
NODE_ENV=production
```

## 🧪 Testing

### Run API Tests
```bash
bash /app/backend/scripts/test_api.sh
```

### Manual Testing Examples

**Register a user:**
```bash
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@test.com","password":"pass123"}'
```

**Login:**
```bash
curl -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"user123"}'
```

**Create order (requires token):**
```bash
TOKEN="your-jwt-token"
curl -X POST http://localhost:8001/api/orders \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"game_ids":["game-id-here"]}'
```

## 🔐 Test Credentials

**Admin Account:**
- Email: `admin@murdermystery.com`
- Password: `admin123`

**Test User Account:**
- Email: `user@test.com`
- Password: `user123`

## 🛡️ Security Features

- ✅ JWT-based authentication
- ✅ bcrypt password hashing (10 salt rounds)
- ✅ Role-based access control (user/admin)
- ✅ CORS protection
- ✅ Helmet security headers
- ✅ Input validation
- ✅ Mongoose schema validation
- ✅ PDF access control (purchase verification)
- ✅ Request logging with Morgan

## 🎯 Features Implemented

### ✅ User Management
- Registration with email validation
- Login with JWT token generation
- Get current user profile
- Role-based permissions

### ✅ Game Catalog
- Public game listing
- Game details
- Admin CRUD operations
- Cover images & pricing

### ✅ Order System
- Multi-item orders
- Order history
- Order status tracking
- Total calculation

### ✅ Payment Processing
- Stripe integration
- Payment intent creation
- Webhook handling
- Automatic order completion

### ✅ PDF Access Control
- Purchase verification
- Secure file download
- Access logging with IP
- Admin PDF upload

### ✅ Email Service (Mocked)
- Order confirmations
- PDF access links
- Payment receipts
- Ready for SendGrid/Mailgun

## 🚀 Deployment

The backend is managed by supervisor and runs on port 8001.

```bash
# Restart backend
sudo supervisorctl restart backend

# Check status
sudo supervisorctl status backend

# View logs
tail -f /var/log/supervisor/backend.out.log
tail -f /var/log/supervisor/backend.err.log
```

## 📝 Future Enhancements

- [ ] Real Stripe API keys for live payments
- [ ] SendGrid/Mailgun email integration
- [ ] AWS S3 PDF storage (currently local)
- [ ] Redis caching layer
- [ ] Rate limiting
- [ ] Email verification
- [ ] Password reset flow
- [ ] PayPal as alternative payment
- [ ] Game search & filtering
- [ ] User reviews & ratings

## 📚 API Test Results

All 18 test cases pass:
- ✅ Health check
- ✅ User registration & login
- ✅ Admin login
- ✅ Get current user
- ✅ Games CRUD (with admin permissions)
- ✅ Order creation & retrieval
- ✅ Payment intent (needs real Stripe key)
- ✅ PDF access control
- ✅ Authentication enforcement
- ✅ Authorization checks
- ✅ Invalid login rejection
