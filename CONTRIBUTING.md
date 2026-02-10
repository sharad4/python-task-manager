# Contributing to Enterprise Task Manager

Thank you for your interest in contributing! This is a portfolio/template project.

## Development Setup

1. Fork the repository
2. Clone your fork
3. Create a feature branch
4. Make your changes
5. Run tests
6. Submit a pull request

## Code Style

### Python (Backend)
- Follow PEP 8
- Use Black for formatting: `black app/`
- Use type hints
- Add docstrings for all functions

### JavaScript (Frontend)
- Follow ESLint rules
- Use ES6+ features
- Functional components over class components
- Custom hooks for reusable logic

## Testing

All new features should include tests.

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Commit Messages

Use conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Build/tooling changes

Example: `feat: add task filtering by priority`

## Questions?

Open an issue for discussion before making major changes.
