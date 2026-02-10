# Enterprise Task Manager - Backend

## Tech Stack
- **FastAPI**: Modern, fast Python web framework
- **PostgreSQL**: Powerful open-source relational database  
- **SQLAlchemy**: Async ORM for database operations
- **Pydantic**: Data validation and settings management
- **JWT**: Stateless authentication
- **Redis**: Caching and session management

## Setup

### Using Docker (Recommended)
```bash
docker-compose up
```

### Local Development
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Run server
uvicorn app.main:app --reload
```

## API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure
```
backend/
├── app/
│   ├── api/          # API routes
│   ├── core/         # Core utilities (config, security)
│   ├── db/           # Database configuration
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic schemas
│   └── main.py       # Application entry point
├── tests/            # Test files
└── requirements.txt  # Python dependencies
```
