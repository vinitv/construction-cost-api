# Standalone Home Repair Cost API - Development Brief

## Project Overview
I need to build a standalone FastAPI application that provides home repair cost estimates similar to Homewyse.com. This will be a separate microservice that my main Property Inspection Analyzer app will call via API key authentication.

## Core Functionality
Create a REST API that returns repair cost estimates with regional adjustments, similar to how Homewyse provides cost calculators for different home improvement projects.

## API Requirements

### Authentication
- Simple API key authentication using headers
- Generate and validate API keys for secure access
- Rate limiting to prevent abuse

### Core Endpoints Structure
```python
# Base endpoint structure
GET /api/v1/repair-cost/{repair_type}?zip_code={zip}&scope={scope}
POST /api/v1/repair-cost/batch  # Multiple estimates at once
GET /api/v1/repair-types  # List all available repair types
GET /api/v1/health  # Health check endpoint
```

### Expected Response Format
```json
{
  "repair_type": "electrical_panel_replacement",
  "location": {
    "zip_code": "90210",
    "region": "Southern California",
    "cost_multiplier": 1.35
  },
  "cost_estimate": {
    "low": 1620,
    "average": 2835,
    "high": 4050,
    "national_base": 2100
  },
  "details": {
    "labor_hours": "6-8",
    "materials_cost_percent": 40,
    "permit_required": true,
    "urgency_level": "critical",
    "description": "Replace main electrical panel and upgrade to current code"
  },
  "factors": {
    "regional_labor_cost": "High",
    "material_availability": "Good",
    "permit_complexity": "Moderate"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Comprehensive Repair Database

### Categories to Include (50+ repair types):

**Electrical System:**
- electrical_panel_replacement: $1200-3000 (6-8 hours)
- outlet_installation: $150-300 (1-2 hours)
- ceiling_fan_installation: $200-500 (2-3 hours)
- electrical_rewiring_partial: $2000-4000 (12-16 hours)

**Plumbing System:**
- pipe_leak_repair: $150-500 (2-4 hours)
- toilet_replacement: $300-800 (3-4 hours)
- water_heater_replacement: $1200-2500 (4-6 hours)
- drain_cleaning: $100-300 (1-2 hours)

**HVAC System:**
- hvac_duct_cleaning: $300-800 (3-5 hours)
- furnace_replacement: $3000-6000 (6-8 hours)
- ac_unit_repair: $200-800 (2-4 hours)

**Roofing:**
- roof_leak_repair: $300-1200 (3-5 hours)
- shingle_replacement_partial: $500-1500 (4-6 hours)
- gutter_repair: $200-600 (2-4 hours)

**Structural/Foundation:**
- foundation_crack_repair: $500-2000 (4-8 hours)
- deck_repair: $400-1200 (4-6 hours)
- window_replacement: $400-1000 (2-4 hours)

## Regional Cost Multipliers

### California Regional Adjustments:
```python
REGIONAL_MULTIPLIERS = {
    # Southern California (High Cost)
    "90210": 1.45,  # Beverly Hills
    "90401": 1.40,  # Santa Monica  
    "92660": 1.35,  # Newport Beach
    "91101": 1.30,  # Pasadena
    
    # Central/Inland California (Moderate Cost)
    "92505": 1.20,  # Riverside
    "93101": 1.25,  # Santa Barbara
    "95101": 1.35,  # San Jose
    
    # Northern California (High Cost)
    "94102": 1.50,  # San Francisco
    "94301": 1.45,  # Palo Alto
    
    # Default California
    "default_ca": 1.25
}
```

## Tech Stack Requirements

### Backend Framework
- **FastAPI** with automatic OpenAPI documentation
- **SQLAlchemy** for database operations (SQLite for simplicity)
- **Pydantic** models for request/response validation
- **python-jose** for API key generation and validation

### Database Schema
```sql
-- repairs table
CREATE TABLE repairs (
    id INTEGER PRIMARY KEY,
    repair_type VARCHAR(100) UNIQUE,
    category VARCHAR(50),
    base_cost_low INTEGER,
    base_cost_high INTEGER,
    base_cost_avg INTEGER,
    labor_hours_min INTEGER,
    labor_hours_max INTEGER,
    materials_percent FLOAT,
    urgency_level VARCHAR(20),
    description TEXT,
    permit_required BOOLEAN
);

-- api_keys table  
CREATE TABLE api_keys (
    id INTEGER PRIMARY KEY,
    key_hash VARCHAR(255),
    name VARCHAR(100),
    created_at TIMESTAMP,
    last_used TIMESTAMP,
    is_active BOOLEAN,
    rate_limit INTEGER DEFAULT 1000
);
```

### Project Structure
```
repair-cost-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── models/
│   │   ├── __init__.py
│   │   ├── repair.py        # Pydantic models
│   │   └── auth.py          # API key models
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── repairs.py       # Repair cost endpoints
│   │   └── auth.py          # Auth endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── cost_calculator.py  # Cost calculation logic
│   │   └── auth_service.py     # API key validation
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py    # Database setup
│   │   └── seed_data.py     # Initial repair data
│   └── utils/
│       ├── __init__.py
│       └── regional.py      # Regional multiplier logic
├── tests/
├── requirements.txt
├── Dockerfile              # Multi-stage Docker build
├── docker-compose.yml      # Local development + production
├── .dockerignore          # Optimize build context
├── .env.example           # Environment variables template
└── README.md
```

## Key Features to Implement

### 1. Smart Cost Calculation
```python
def calculate_repair_cost(repair_type: str, zip_code: str, scope: str = "average"):
    base_cost = get_base_cost(repair_type)
    regional_multiplier = get_regional_multiplier(zip_code)
    
    # Apply scope adjustments
    scope_multipliers = {"minimal": 0.8, "average": 1.0, "comprehensive": 1.3}
    
    final_cost = base_cost * regional_multiplier * scope_multipliers[scope]
    return cost_breakdown
```

### 2. API Key Authentication Middleware
```python
async def verify_api_key(api_key: str = Header(...)):
    if not validate_key(api_key):
        raise HTTPException(status_code=401, detail="Invalid API key")
    update_last_used(api_key)
    return api_key
```

### 3. Rate Limiting
- 1000 requests per hour per API key
- Graceful degradation with proper error messages

### 4. Data Validation
- Zip code format validation
- Repair type validation against available options
- Input sanitization for security

## Docker Deployment Configuration

### Multi-Stage Dockerfile
```dockerfile
# Multi-stage build for production optimization
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Production stage
FROM python:3.11-slim

WORKDIR /app

# Copy installed packages from builder stage
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY ./app ./app
COPY ./alembic.ini .
COPY ./migrations ./migrations

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

# Make sure scripts in .local are usable
ENV PATH=/root/.local/bin:$PATH

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
```

### Docker Compose for Development
```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  repair-cost-api:
    build: 
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./repair_costs.db
      - API_KEY_SECRET=your-secret-key-here
      - ENVIRONMENT=development
      - LOG_LEVEL=debug
    volumes:
      - ./app:/app/app  # Hot reload for development
      - ./data:/app/data  # Persist SQLite database
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### Docker Compose for Production
```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  repair-cost-api:
    build: 
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./data/repair_costs.db
      - API_KEY_SECRET=${API_KEY_SECRET}
      - ENVIRONMENT=production
      - LOG_LEVEL=info
      - WORKERS=4
    volumes:
      - ./data:/app/data  # Persist database
      - ./logs:/app/logs  # Persist logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Optional: Add nginx reverse proxy
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl  # SSL certificates
    depends_on:
      - repair-cost-api
    restart: unless-stopped
```

### Environment Configuration
```bash
# .env.example
DATABASE_URL=sqlite:///./data/repair_costs.db
API_KEY_SECRET=your-super-secret-key-for-jwt-signing
ENVIRONMENT=development
LOG_LEVEL=debug
WORKERS=1

# Production overrides
# DATABASE_URL=postgresql://user:pass@db:5432/repair_costs
# WORKERS=4
# LOG_LEVEL=info
```

### .dockerignore
```
# .dockerignore
__pycache__
*.pyc
*.pyo
*.pyd
.git
.gitignore
README.md
.env
.venv
venv/
.pytest_cache
.coverage
htmlcov/
.DS_Store
tests/
docs/
*.log
data/
logs/
```

## Deployment Commands

### Local Development
```bash
# Build and run for development
docker-compose -f docker-compose.dev.yml up --build

# Run in detached mode
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f repair-cost-api

# Stop services
docker-compose -f docker-compose.dev.yml down
```

### Production Deployment
```bash
# Build for production
docker-compose -f docker-compose.prod.yml build

# Deploy to production
docker-compose -f docker-compose.prod.yml up -d

# Scale API instances
docker-compose -f docker-compose.prod.yml up -d --scale repair-cost-api=3

# Update deployment
docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```

### Cloud Deployment Options

**1. Deploy to DigitalOcean/AWS/GCP:**
```bash
# Build and push to registry
docker build -t your-registry/repair-cost-api:latest .
docker push your-registry/repair-cost-api:latest

# Deploy on cloud instance
docker run -d \
  --name repair-cost-api \
  -p 8000:8000 \
  -e DATABASE_URL=sqlite:///./data/repair_costs.db \
  -e API_KEY_SECRET=your-secret \
  -v /opt/repair-api/data:/app/data \
  your-registry/repair-cost-api:latest
```

**2. Railway/Render Deployment:**
```dockerfile
# Optimized for platform deployment
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

## Container Optimization Features

### Multi-stage Build Benefits:
- **Smaller Image**: Removes build dependencies from final image
- **Security**: Minimal attack surface
- **Performance**: Faster startup and deployment

### Production Readiness:
- **Health Checks**: Automatic container health monitoring
- **Non-root User**: Security best practice
- **Proper Logging**: Structured logs for monitoring
- **Graceful Shutdown**: Handles SIGTERM properly

### Scalability:
- **Worker Configuration**: Adjustable based on load
- **Load Balancing**: Ready for multiple instances
- **Resource Limits**: Memory and CPU constraints

## Success Criteria

- ✅ Single command deployment: `docker-compose up`
- ✅ Production-ready with health checks and monitoring
- ✅ Persistent data storage between container restarts
- ✅ Easy scaling and load balancing
- ✅ Secure with non-root user and minimal dependencies
- ✅ Fast builds with multi-stage optimization
- ✅ Cloud deployment ready (Railway, DigitalOcean, AWS)

## Development Priorities

1. **Core FastAPI Setup**
   - Basic app structure with routers
   - Database connection and models
   - API key authentication system

2. **Repair Cost Database**
   - Seed database with 50+ repair types
   - Regional multiplier calculation
   - Cost calculation service

3. **API Endpoints**
   - Single repair cost lookup
   - Batch cost estimation
   - Available repair types listing

4. **Security & Performance**
   - API key generation and validation
   - Rate limiting implementation
   - Input validation and sanitization

5. **Documentation & Testing**
   - OpenAPI documentation
   - Unit tests for cost calculations
   - Integration tests for API endpoints

## Success Criteria

- ✅ Returns accurate cost estimates for 50+ repair types
- ✅ Applies regional multipliers for California zip codes
- ✅ Secure API key authentication
- ✅ Rate limiting to prevent abuse
- ✅ Comprehensive API documentation
- ✅ Easy deployment with Docker
- ✅ Fast response times (<200ms)

## Usage Example
```python
# How the main app will use this API
import requests

headers = {"X-API-Key": "your-api-key-here"}
response = requests.get(
    "http://repair-api:8000/api/v1/repair-cost/electrical_panel_replacement?zip_code=90210", 
    headers=headers
)
cost_data = response.json()
```

Please help me build this standalone repair cost API step by step, starting with the FastAPI project structure and database setup.