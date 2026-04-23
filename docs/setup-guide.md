# CareerConnect Setup Guide

## Prerequisites

- **Python 3.11+** - Backend development
- **Node.js 18+** - Frontend development
- **npm** or **yarn** - Package management
- **Git** - Version control
- **OpenAI API Key** (optional) - AI features

## Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url>
cd Better_assessment
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your configuration

# Initialize database
flask db upgrade

# Start development server
python run.py
```

The backend will be available at `http://localhost:5000`

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install
# or: yarn install

# Start development server
npm start
# or: yarn start
```

The frontend will be available at `http://localhost:3000`

## Detailed Setup Instructions

### Backend Configuration

#### Environment Variables (.env)
```bash
# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=development
FLASK_DEBUG=True

# Database
DATABASE_URL=sqlite:///careerconnect.db

# Security
JWT_SECRET_KEY=your-secret-key-change-in-production

# AI Services (Optional)
OPENAI_API_KEY=your-openai-api-key-here
```

#### Database Setup
```bash
# Initialize migrations
flask db init

# Create initial migration
flask db migrate -m "Initial migration"

# Apply migrations
flask db upgrade

# (Optional) Create test data
python -c "
from app import create_app, db
from app.models import User, Task
app = create_app()
with app.app_context():
    user = User(email='admin@example.com', password='admin123', name='Admin User')
    db.session.add(user)
    db.session.commit()
    print('Test user created: admin@example.com / admin123')
"
```

#### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_models.py

# Run with verbose output
pytest -v
```

### Frontend Configuration

#### Environment Variables
Create `.env` in the frontend directory:
```bash
# API Configuration
REACT_APP_API_URL=http://localhost:5000/api

# Optional: Feature flags
REACT_APP_ENABLE_AI_FEATURES=true
```

#### Available Scripts
```bash
# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test

# Run tests with coverage
npm test -- --coverage

# Lint code
npm run lint

# Format code
npm run format

# Type check
npm run type-check
```

## Development Workflow

### 1. Making Changes
```bash
# Backend changes
cd backend
# Make changes to Python files
# Run tests: pytest
# Restart server: python run.py

# Frontend changes
cd frontend
# Make changes to React/TypeScript files
# Tests run automatically in watch mode
# Server hot-reloads automatically
```

### 2. Database Migrations
```bash
cd backend

# Create new migration after model changes
flask db migrate -m "Description of changes"

# Apply migration
flask db upgrade

# Rollback migration (if needed)
flask db downgrade
```

### 3. Testing Strategy
```bash
# Backend testing
cd backend
pytest tests/                    # Run all tests
pytest tests/test_models.py     # Run model tests
pytest tests/test_api.py        # Run API tests

# Frontend testing
cd frontend
npm test                        # Run all tests
npm test -- --watch             # Watch mode
npm test -- --coverage          # With coverage
```

## API Documentation

### Authentication Endpoints
```bash
# Register new user
POST /api/auth/register
{
  "email": "user@example.com",
  "password": "password123",
  "name": "User Name"
}

# Login user
POST /api/auth/login
{
  "email": "user@example.com",
  "password": "password123"
}

# Get current user
GET /api/auth/me
Authorization: Bearer <token>
```

### Task Endpoints
```bash
# Get all tasks
GET /api/tasks
Authorization: Bearer <token>

# Create task
POST /api/tasks
Authorization: Bearer <token>
{
  "title": "Task title",
  "description": "Task description",
  "priority": "medium",
  "due_date": "2023-12-31T23:59:59Z"
}

# Update task
PUT /api/tasks/{task_id}
Authorization: Bearer <token>
{
  "status": "completed",
  "priority": "high"
}

# Delete task
DELETE /api/tasks/{task_id}
Authorization: Bearer <token>

# Get task statistics
GET /api/tasks/stats
Authorization: Bearer <token>
```

## Troubleshooting

### Common Issues

#### Backend Issues
```bash
# Problem: Module not found errors
# Solution: Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Problem: Database errors
# Solution: Recreate database
rm careerconnect.db
flask db upgrade

# Problem: Permission denied
# Solution: Check file permissions
chmod +x run.py
```

#### Frontend Issues
```bash
# Problem: Port already in use
# Solution: Kill process or use different port
lsof -ti:3000 | xargs kill  # macOS/Linux
netstat -ano | findstr :3000  # Windows

# Problem: Node modules issues
# Solution: Clean install
rm -rf node_modules package-lock.json
npm install

# Problem: TypeScript errors
# Solution: Check types
npm run type-check
```

#### AI Service Issues
```bash
# Problem: OpenAI API errors
# Solution: Check API key and quota
echo $OPENAI_API_KEY  # Verify key is set

# Problem: AI features not working
# Solution: Check environment variables
# Verify OPENAI_API_KEY is set in backend/.env
```

### Debug Mode

#### Backend Debugging
```bash
# Enable debug mode
export FLASK_DEBUG=True
python run.py

# Use Flask debugger
# Set breakpoints in code using: import pdb; pdb.set_trace()
```

#### Frontend Debugging
```bash
# Enable verbose logging
REACT_APP_LOG_LEVEL=debug npm start

# Use browser dev tools
# - Network tab for API calls
# - Console for errors
# - React DevTools for component state
```

## Production Deployment

### Backend Deployment
```bash
# Install production dependencies
pip install gunicorn

# Set production environment
export FLASK_ENV=production

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

### Frontend Deployment
```bash
# Build for production
npm run build

# Serve static files
# Use nginx, Apache, or serve:
npm install -g serve
serve -s build -l 3000
```

### Environment Configuration
```bash
# Production .env
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_URL=postgresql://user:pass@localhost/careerconnect
JWT_SECRET_KEY=strong-production-secret
OPENAI_API_KEY=production-api-key
```

## Development Tips

### 1. Code Quality
```bash
# Backend formatting
pip install black isort
black app/
isort app/

# Frontend formatting
npm run lint
npm run format
```

### 2. Git Workflow
```bash
# Feature branch workflow
git checkout -b feature/new-feature
# Make changes
git add .
git commit -m "Add new feature"
git push origin feature/new-feature
# Create pull request
```

### 3. Performance Monitoring
```bash
# Backend profiling
python -m cProfile -o profile.stats run.py

# Frontend performance
npm install -g webpack-bundle-analyzer
npm run build
npx webpack-bundle-analyzer build/static/js/*.js
```

## Security Considerations

### Development Security
- Use environment variables for secrets
- Don't commit .env files
- Use HTTPS in production
- Keep dependencies updated
- Run security scans regularly

### API Security
- Validate all inputs
- Use parameterized queries
- Implement rate limiting
- Secure CORS configuration
- Use JWT tokens properly

This setup guide provides everything needed to get CareerConnect running in development and prepare it for production deployment.
