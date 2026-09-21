# SIGAI - Système Intégré de Gestion des Actifs Informatiques

A comprehensive IT asset management system for the Ministry of Tourism, featuring a modern React frontend and Django REST Framework backend with enterprise-grade security.

## 🚀 Features

### Asset Management
- **Asset Tracking**: Track computers, servers, printers, scanners, routers, and other IT equipment
- **Asset Lifecycle**: Monitor asset status (in stock, assigned, in repair, retired)
- **Warranty Management**: Track purchase dates and warranty expiration
- **Location Tracking**: Know where each asset is located

### User Management
- **Role-Based Access Control**: Admin DSI, Chef de Service, Agent, Auditeur roles
- **User Attribution**: Assign assets to specific users
- **Direction Management**: Organize users by organizational direction

### License Management
- **Software License Tracking**: Monitor software licenses and expiration dates
- **License Assignment**: Link licenses to specific assets
- **Encrypted Storage**: License keys stored with Fernet encryption

### Audit & Reporting
- **Comprehensive Audit Logs**: Track all system changes and security events
- **Dashboard Analytics**: Real-time statistics and visualizations
- **Export Functionality**: Export data to PDF and Excel formats

### Security
- **JWT Authentication**: Secure token-based authentication with refresh tokens
- **Password Security**: Strong password requirements (12+ chars, uppercase, lowercase, digit, special)
- **Account Lockout**: Automatic account lockout after 5 failed login attempts
- **Rate Limiting**: API endpoint throttling to prevent abuse
- **Input Validation**: Comprehensive input sanitization and SQL injection prevention
- **Security Headers**: CSP, X-Frame-Options, X-XSS-Protection, and more
- **Audit Logging**: All security events logged for compliance

## 🛠 Tech Stack

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Routing**: React Router v6
- **Forms**: React Hook Form with Zod validation
- **UI Components**: Lucide React icons
- **HTTP Client**: Axios with interceptors

### Backend
- **Framework**: Django 5 with Django REST Framework
- **Authentication**: rest_framework_simplejwt
- **Database**: SQLite (development), PostgreSQL (production)
- **ORM**: Django ORM with parameterized queries
- **Encryption**: cryptography.fernet for sensitive data
- **CORS**: django-cors-headers
- **Filtering**: django-filter

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Git

## 🔧 Installation

### Backend Setup

```bash
cd sigai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Seed initial data (optional)
python manage.py seed_data

# Run development server
python manage.py runserver
```

The backend API will be available at `http://localhost:8000/api/v1/`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment configuration
cp .env.example .env

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 📁 Project Structure

```
ITSM/
├── frontend/                 # React frontend application
│   ├── src/
│   │   ├── api/             # API client and endpoints
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Page components
│   │   ├── stores/          # Zustand state management
│   │   ├── hooks/           # Custom React hooks
│   │   ├── lib/             # Utility functions
│   │   └── types/           # TypeScript type definitions
│   ├── public/              # Static assets
│   └── package.json
├── sigai/                   # Django backend application
│   ├── authentication/      # User authentication and authorization
│   ├── assets/             # Asset management
│   ├── organizations/      # Organizational structure
│   ├── audit/              # Audit logging
│   ├── dashboard/          # Dashboard analytics
│   ├── config/             # Django configuration
│   │   ├── settings/       # Environment-specific settings
│   │   ├── middleware.py   # Custom middleware
│   │   └── urls.py         # URL routing
│   ├── manage.py           # Django management script
│   └── requirements.txt    # Python dependencies
├── SECURITY.md             # Security documentation
└── README.md              # This file
```

## 🔐 Security

This application implements comprehensive security measures:

- **OWASP Top 10 Coverage**: Addresses major web application security risks
- **Authentication**: JWT with refresh token rotation and blacklisting
- **Authorization**: Role-based access control (RBAC)
- **Input Validation**: Server-side validation and sanitization
- **SQL Injection Prevention**: Parameterized queries via Django ORM
- **XSS Protection**: Content Security Policy and input escaping
- **CSRF Protection**: Django CSRF middleware
- **Rate Limiting**: API endpoint throttling
- **Security Headers**: CSP, X-Frame-Options, X-XSS-Protection, etc.
- **Audit Logging**: Comprehensive security event logging
- **Password Security**: Strong password requirements and hashing

For detailed security information, see [SECURITY.md](SECURITY.md)

## 🚀 Usage

### Default Credentials

After running the seed data command, you can use:

- **Email**: admin@ministere.ma
- **Password**: Admin@1234

### API Endpoints

#### Authentication
- `POST /api/v1/auth/login/` - User login
- `POST /api/v1/auth/token/refresh/` - Refresh access token
- `POST /api/v1/auth/logout/` - User logout
- `POST /api/v1/auth/password-reset/` - Request password reset
- `GET /api/v1/auth/me/` - Get current user info

#### Assets
- `GET /api/v1/actifs/` - List all assets
- `POST /api/v1/actifs/` - Create new asset
- `GET /api/v1/actifs/{id}/` - Get asset details
- `PUT /api/v1/actifs/{id}/` - Update asset
- `DELETE /api/v1/actifs/{id}/` - Delete asset

#### Users
- `GET /api/v1/users/` - List all users (Admin only)
- `POST /api/v1/users/register/` - Register new user (public)

## 📊 Dashboard

The dashboard provides:
- **Asset Statistics**: Total assets, by type, by status
- **Attribution Overview**: Active attributions by direction
- **Warranty Expiration**: Assets with expiring warranties
- **Recent Activity**: Latest system changes

## 🔧 Development

### Running Tests

```bash
# Backend tests
cd sigai
python manage.py test

# Frontend tests
cd frontend
npm test
```

### Code Style

- **Backend**: Follow PEP 8 guidelines
- **Frontend**: Follow ESLint rules

## 📝 License

This project is proprietary software for the Ministry of Tourism.

## 👥 Team

Ministry of Tourism - DSI (Direction des Systèmes d'Information)

## 📞 Support

For support, contact the DSI team at dsi@ministere.ma

---

**Version**: 1.0.0  
**Last Updated**: June 2026
