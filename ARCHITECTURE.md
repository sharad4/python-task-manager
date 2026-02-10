# Architecture Documentation

## System Overview

Enterprise Task Manager follows a modern three-tier architecture:

1. **Presentation Layer** (React 19)
2. **Application Layer** (FastAPI)
3. **Data Layer** (PostgreSQL + Redis)

## Backend Architecture

### Layer Structure

```
┌─────────────────────────────────┐
│     API Endpoints (Routes)      │  ← HTTP requests
├─────────────────────────────────┤
│    Dependencies & Middleware    │  ← Auth, CORS, etc.
├─────────────────────────────────┤
│      Services (Business Logic)  │  ← Core functionality
├─────────────────────────────────┤
│    Repository (Data Access)     │  ← Database operations
├─────────────────────────────────┤
│    Models (SQLAlchemy ORM)      │  ← Database schema
└─────────────────────────────────┘
```

### Design Patterns

**Dependency Injection**
- FastAPI's Depends() for clean dependency management
- Easy testing with dependency overrides
- Automatic parameter validation

**Repository Pattern**
- Abstraction over data access
- Easier to test business logic
- Can swap database implementations

**Service Layer**
- Business logic separated from routes
- Reusable across different endpoints
- Easier to maintain and test

### Authentication Flow

```
┌──────┐      ┌────────┐      ┌──────────┐      ┌──────────┐
│Client│─────>│ Login  │─────>│  Verify  │─────>│  Create  │
└──────┘      │Endpoint│      │Password  │      │JWT Token │
              └────────┘      └──────────┘      └──────────┘
                                                      │
                                                      ▼
              ┌────────┐      ┌──────────┐      ┌──────────┐
              │Response│<─────│  Store   │<─────│  Return  │
              │w/Token │      │  Token   │      │  Token   │
              └────────┘      └──────────┘      └──────────┘
```

## Frontend Architecture

### Component Structure

```
App
├── Router
│   ├── Public Routes
│   │   ├── Login
│   │   └── Register
│   └── Protected Routes (ProtectedRoute)
│       └── Layout
│           ├── Dashboard
│           └── TaskList
│               └── TaskForm
```

### State Management (Zustand)

```javascript
// Global State
├── authStore
│   ├── user
│   ├── isAuthenticated
│   └── actions (login, logout, etc.)
└── [other stores as needed]
```

### Data Flow

```
┌──────────┐
│Component │
└────┬─────┘
     │
     ├──> Read State (Zustand)
     │
     └──> API Call (Axios)
           │
           ├──> Request Interceptor (add token)
           │
           ├──> Server Response
           │
           ├──> Response Interceptor (handle errors)
           │
           └──> Update State
                 │
                 └──> Component Re-renders
```

## Database Schema

### Users Table
```sql
users
├── id (PK)
├── email (unique)
├── hashed_password
├── full_name
├── is_active
├── is_superuser
├── is_verified
├── created_at
└── updated_at
```

### Tasks Table
```sql
tasks
├── id (PK)
├── title
├── description
├── priority
├── status
├── due_date
├── owner_id (FK -> users.id)
├── project_id (FK -> projects.id)
├── created_at
└── updated_at
```

### Projects Table
```sql
projects
├── id (PK)
├── name
├── description
├── owner_id (FK -> users.id)
├── created_at
└── updated_at

project_members (Many-to-Many)
├── project_id (FK)
├── user_id (FK)
└── joined_at
```

## Security Measures

1. **Password Security**
   - Bcrypt hashing with automatic salting
   - Minimum password requirements
   - Never log or expose passwords

2. **JWT Tokens**
   - Short-lived access tokens (30 min)
   - Long-lived refresh tokens (7 days)
   - Tokens signed with secret key
   - Automatic expiration checking

3. **CORS**
   - Configurable allowed origins
   - Credentials support for cookies
   - Pre-flight request handling

4. **SQL Injection Prevention**
   - SQLAlchemy ORM parameterized queries
   - Input validation with Pydantic
   - Type checking

5. **XSS Prevention**
   - React auto-escapes output
   - Content Security Policy headers
   - Sanitized user input

## Scalability Considerations

### Horizontal Scaling
- Stateless API design (JWT instead of sessions)
- Database connection pooling
- Redis for distributed caching
- Load balancer ready

### Performance Optimizations
- Async I/O throughout
- Database query optimization
- Lazy loading relationships
- Frontend code splitting
- CDN for static assets

### Monitoring
- Health check endpoints
- Structured logging (JSON format)
- Error tracking with Sentry (optional)
- Performance metrics

## Deployment Architecture

```
                    ┌──────────────┐
                    │ Load Balancer│
                    └──────┬───────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
        ┌───▼──┐       ┌───▼──┐       ┌───▼──┐
        │API #1│       │API #2│       │API #3│
        └───┬──┘       └───┬──┘       └───┬──┘
            │              │              │
            └──────────────┼──────────────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
        ┌───▼──────┐   ┌──▼─────┐    ┌──▼─────┐
        │PostgreSQL│   │  Redis │    │Frontend│
        │(Primary) │   │ (Cache)│    │  CDN   │
        └──────────┘   └────────┘    └────────┘
```

## Technology Decisions

### Why FastAPI?
- Modern Python framework
- Async support out of the box
- Auto-generated API docs
- Type hints for better IDE support
- Excellent performance

### Why React 19?
- Latest features and optimizations
- Large ecosystem
- Great developer experience
- Virtual DOM for performance
- Component reusability

### Why PostgreSQL?
- ACID compliant
- Excellent for relational data
- JSON support (JSONB)
- Mature and battle-tested
- Great performance

### Why Zustand over Redux?
- Much smaller bundle size
- Simpler API, less boilerplate
- No Provider wrapper needed
- Great TypeScript support
- Sufficient for most use cases

### Why Tailwind CSS?
- Utility-first approach
- Highly customizable
- Small production bundle
- No naming conflicts
- Fast development
