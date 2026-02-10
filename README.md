# Enterprise Task Manager

A modern, production-ready task management system built with FastAPI (Python) and React 19.

## 🚀 Features

### Backend (FastAPI)
- **Modern Python**: FastAPI with async/await support
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT-based auth with access/refresh tokens
- **Security**: Password hashing with bcrypt, CORS enabled
- **API Documentation**: Auto-generated Swagger/OpenAPI docs
- **Validation**: Pydantic v2 for request/response validation
- **Architecture**: Clean architecture with services, repositories
- **Caching**: Redis integration for session management

### Frontend (React 19)
- **Modern React**: React 19 with latest features
- **Routing**: React Router v6 for navigation
- **State Management**: Zustand for lightweight global state
- **Styling**: Tailwind CSS for modern UI
- **API Client**: Axios with interceptors
- **Notifications**: React Hot Toast for user feedback
- **Build Tool**: Vite for fast development

## 📋 Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+ (optional, for caching)
- Docker & Docker Compose (optional)

## 🛠️ Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone <your-repo-url>
cd enterprise-task-manager

# Start all services
docker-compose up

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Manual Setup

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Run migrations (optional - auto-created on startup)
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
# Create .env file with:
# VITE_API_URL=http://localhost:8000

# Start development server
npm run dev
```

## 📁 Project Structure

```
enterprise-task-manager/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes and endpoints
│   │   │   ├── v1/
│   │   │   │   └── endpoints/  # Auth, users, tasks, projects
│   │   │   └── dependencies.py  # Shared dependencies
│   │   ├── core/           # Core functionality
│   │   │   ├── config.py   # Configuration management
│   │   │   └── security.py # Auth & security utilities
│   │   ├── db/             # Database configuration
│   │   │   └── base.py     # SQLAlchemy setup
│   │   ├── models/         # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── task.py
│   │   │   └── project.py
│   │   ├── schemas/        # Pydantic schemas
│   │   │   ├── user.py
│   │   │   ├── task.py
│   │   │   └── project.py
│   │   └── main.py         # Application entry point
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/               # React 19 frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── common/     # Shared components
│   │   │   │   ├── Layout.jsx
│   │   │   │   └── ProtectedRoute.jsx
│   │   │   └── features/   # Feature-specific components
│   │   │       ├── auth/   # Login, Register
│   │   │       ├── dashboard/  # Dashboard view
│   │   │       └── tasks/  # Task management
│   │   ├── hooks/          # Custom React hooks
│   │   ├── services/       # API services
│   │   │   └── api.js      # Axios configuration
│   │   ├── store/          # Zustand stores
│   │   │   └── authStore.js
│   │   ├── styles/         # Global styles
│   │   │   └── index.css
│   │   ├── App.jsx         # Main app component
│   │   └── main.jsx        # Entry point
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
│
└── docker-compose.yml      # Docker orchestration

```

## 🔐 Authentication Flow

1. **Register**: Create account with email/password
2. **Login**: Receive access token (30min) + refresh token (7 days)
3. **Access Protected Routes**: Include Bearer token in Authorization header
4. **Token Refresh**: Use refresh token to get new access token
5. **Logout**: Clear tokens from storage

## 🌐 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens

### Users
- `GET /api/v1/users/me` - Get current user info
- `PUT /api/v1/users/me` - Update user profile

### Tasks
- `GET /api/v1/tasks/` - List all tasks
- `POST /api/v1/tasks/` - Create new task
- `GET /api/v1/tasks/{id}` - Get task details
- `PUT /api/v1/tasks/{id}` - Update task
- `DELETE /api/v1/tasks/{id}` - Delete task

### Projects
- `GET /api/v1/projects/` - List all projects
- `POST /api/v1/projects/` - Create new project
- `GET /api/v1/projects/{id}` - Get project details

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
pytest --cov=app tests/  # With coverage
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🚀 Deployment

### Production Build

#### Backend
```bash
cd backend
docker build -t task-manager-backend .
docker run -p 8000:8000 task-manager-backend
```

#### Frontend
```bash
cd frontend
npm run build
# Serve the dist/ folder with nginx or any static server
```

### Environment Variables (Production)

**Backend (.env)**
```env
ENVIRONMENT=production
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
SECRET_KEY=<generate-with-openssl-rand-hex-32>
REDIS_URL=redis://redis:6379/0
CORS_ORIGINS=https://yourdomain.com
```

**Frontend (.env)**
```env
VITE_API_URL=https://api.yourdomain.com
```

## 📚 Tech Stack Details

### Backend
- **FastAPI 0.115+**: Modern async Python framework
- **SQLAlchemy 2.0**: Async ORM for database operations
- **Pydantic v2**: Data validation and settings
- **PostgreSQL 15**: Relational database
- **Redis**: Caching and session storage
- **Alembic**: Database migrations
- **Python-JOSE**: JWT token handling
- **Passlib**: Password hashing

### Frontend
- **React 19**: Latest React with new features
- **React Router v6**: Client-side routing
- **Zustand**: Lightweight state management
- **Axios**: HTTP client with interceptors
- **Tailwind CSS**: Utility-first CSS framework
- **Vite 5**: Next-generation build tool
- **React Hot Toast**: Beautiful notifications

## 🎯 Best Practices Implemented

### Backend
✅ Async/await throughout for optimal performance  
✅ Dependency injection for testability  
✅ Repository pattern for data access  
✅ Service layer for business logic  
✅ Comprehensive error handling  
✅ Request/response validation with Pydantic  
✅ JWT authentication with refresh tokens  
✅ Password hashing with bcrypt  
✅ Database connection pooling  
✅ Environment-based configuration  
✅ API versioning  
✅ CORS configuration  
✅ Comprehensive inline documentation  

### Frontend
✅ Component-based architecture  
✅ Protected routes for auth  
✅ Centralized API service  
✅ Global state management  
✅ Responsive design with Tailwind  
✅ Error boundaries  
✅ Loading states  
✅ Form validation  
✅ Toast notifications  
✅ Clean code organization  

## 📖 Additional Documentation

- [Backend API Documentation](http://localhost:8000/docs) - Interactive Swagger UI
- [ReDoc API Documentation](http://localhost:8000/redoc) - Alternative API docs
- Backend README: [backend/README.md](backend/README.md)

## 🤝 Contributing

This is a portfolio project demonstrating enterprise-level architecture and best practices.

## 📄 License

MIT License - Feel free to use this project as a template for your own applications.

## 💡 Learning Resources

This project demonstrates:
- Modern Python async patterns
- FastAPI best practices
- React 19 features and patterns
- JWT authentication implementation
- Docker containerization
- RESTful API design
- Database relationships
- State management patterns

## 📞 Support

For questions or feedback, please open an issue in the repository.

---

**Built with ❤️ as a portfolio project showcasing modern full-stack development**
