# Data Transformer API

## Overview

A powerful FastAPI-based data transformation service that allows you to process CSV files through configurable transformation pipelines. The API supports various transformation operations like filtering, renaming, and text case conversion, with built-in authentication and rate limiting.

## Features

- **CSV Data Processing**: Upload and transform CSV files with configurable pipelines
- **Multiple Transformations**: Filter rows, rename columns, uppercase/lowercase text
- **Pipeline Configuration**: Define custom transformation steps in JSON format
- **Authentication**: Secure API key-based authentication
- **Rate Limiting**: Built-in protection against API abuse
- **Redis Integration**: Persistent storage for transformation enable/disable states
- **Docker Support**: Easy deployment with Docker and Docker Compose
- **Comprehensive Testing**: Full test suite with mocked dependencies

## Setup

Install dependencies:
```bash
pip install -r requirements.txt
```

## Environment Variables

### Quick Setup
Use the provided setup script or Makefile command:
```bash
# Option 1: Use setup script
./setup-env.sh

# Option 2: Use Makefile (recommended)
make setup-env
```

### Manual Setup
Create a `.env` file with the following variables:
```bash
# Create .env file manually
cat > .env << EOF
# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_PORT=6379

# API Configuration
API_PORT=8000
API_KEY=your-secret-api-key-here

# Rate Limiting
DISABLE_RATE_LIMIT=false
EOF
```

### Required Environment Variables:
- `REDIS_URL`: The Redis connection string. Default is `redis://localhost:6379/0`.
- `API_KEY`: Your secret API key for authentication. **Change this in production!**
- `DISABLE_RATE_LIMIT`: Set to `"true"` to disable rate limiting (useful for development/testing). Default is `"false"`.
- `API_PORT`: Port for the API service (default: 8000)
- `REDIS_PORT`: Port for Redis service (default: 6379)

### Security Notes:
- Never commit your actual API key to version control
- Use a strong, randomly generated key in production
- The default API key is for development only

## Quick Start

### Run the app locally

```bash
uvicorn app.main:app --reload
```

The API will be available at [http://localhost:8000](http://localhost:8000)

### API Documentation

Once running, you can access:
- **Interactive API docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Alternative docs**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **OpenAPI schema**: [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

## Docker

Build the image:
```bash
docker build -t data-transformer-api .
```

Run the container:
```bash
# Basic run
docker run -d -p 8000:8000 data-transformer-api

# With environment variables
docker run -d \
  -p 8000:8000 \
  -e API_KEY=your-secret-api-key-here \
  -e REDIS_URL=redis://host.docker.internal:6379/0 \
  data-transformer-api
```

## Docker Compose (API + Redis)

### Setup Environment
First, create a `.env` file from the example:
```bash
# Create .env file with your configuration
cat > .env << EOF
# Redis Configuration
REDIS_URL=redis://redis:6379/0
REDIS_PORT=6379

# API Configuration
API_PORT=8000
API_KEY=your-secret-api-key-here

# Rate Limiting
DISABLE_RATE_LIMIT=false
EOF
```

### Run Services
To run both the API and Redis together:
```bash
# Option 1: Using Makefile (recommended - auto-sets up .env)
make dev

# Option 2: Using docker-compose directly
docker-compose up --build

# Option 3: Run in detached mode
make docker-up-d
```

**Note**: The API will automatically wait for Redis to be ready before starting. This prevents connection errors during startup.

- The API will be available at [http://localhost:8000](http://localhost:8000)
- Redis will be available at `redis://localhost:6379/0`
- Redis data is persisted in a Docker volume

### Custom Ports
You can customize ports by setting environment variables:
```bash
API_PORT=9000 REDIS_PORT=6380 docker-compose up --build
```

## API Usage

### Transform Data Endpoint
`POST /transform`

- Accepts a CSV file upload and a pipeline definition (as JSON string in a form field).
- Returns the transformed data as JSON.

### Pipeline Format

A transformation pipeline is defined as a JSON array of transformation steps. Each step has a `name` and `config` object:

```json
[
  {"name": "filter", "config": {"column": "role", "value": "Engineer"}},
  {"name": "rename", "config": {"old": "name", "new": "full_name"}},
  {"name": "uppercase", "config": {"column": "full_name"}},
  {"name": "lowercase", "config": {"column": "department"}}
]
```

**Pipeline Validation:**
- Each step must have a unique name
- Input/output column names cannot conflict within a step
- All referenced transformations must be enabled in Redis

### Example cURL Usage
```bash
curl -X POST "http://localhost:8000/transform" \
  -H "Authorization: Bearer your-secret-api-key-here" \
  -F "file=@yourdata.csv" \
  -F 'pipeline=[{"name": "filter", "config": {"column": "role", "value": "Engineer"}}, {"name": "rename", "config": {"old": "name", "new": "full_name"}}, {"name": "uppercase", "config": {"column": "full_name"}}, {"name": "lowercase", "config": {"column": "department"}}]'
```

- Replace `yourdata.csv` with your CSV file path.
- Replace `your-secret-api-key-here` with your actual API key.
- The pipeline can be customized with any combination of registered transformations.

### Sample CSV Data
For testing, you can use this sample data:
```csv
name,role,department,company
John Doe,Developer,Engineering,TechCorp
Jane Smith,Manager,Marketing,InnovateInc
Bob Johnson,Developer,Engineering,TechCorp
Alice Brown,Designer,Design,CreativeCo
```

### Available Transformations

| Transformation | Description | Config Example |
|----------------|-------------|----------------|
| `filter` | Filter rows by column value | `{"column": "role", "value": "Developer"}` |
| `rename` | Rename a column | `{"old": "name", "new": "full_name"}` |
| `uppercase` | Convert column to uppercase | `{"column": "name"}` |
| `lowercase` | Convert column to lowercase | `{"column": "department"}` |

### Management Endpoints

The API also provides endpoints to manage transformation states:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/transform/enable/{name}` | POST | Enable a transformation |
| `/transform/disable/{name}` | POST | Disable a transformation |
| `/transform/status/{name}` | GET | Check transformation status |

### Authentication
All endpoints (except `/`, `/health`, `/docs`, `/openapi.json`, `/redoc`) require API key authentication using Bearer token in the Authorization header.

**Setup:**
1. Copy `.env.example` to `.env`
2. Set your `API_KEY` in the `.env` file
3. Use the API key in your requests: `Authorization: Bearer your-api-key`

### Rate Limiting
The API includes rate limiting to prevent abuse:

- **Transform endpoint**: 10 requests per minute
- **Enable/Disable endpoints**: 5 requests per minute  
- **Status endpoint**: 30 requests per minute

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Maximum requests per window
- `X-RateLimit-Remaining`: Remaining requests in current window
- `X-RateLimit-Reset`: Time when the rate limit resets

## Development

### Install Development Dependencies
```bash
pip install -r requirements-dev.txt
```

### Available Commands
View all available commands:
```bash
make help
```

### Code Quality Tools
The project includes several tools to maintain code quality:

```bash
# Run all checks
make check

# Individual commands
make lint      # Run flake8 linting
make format    # Run black formatting
make isort     # Sort imports
make typecheck # Run mypy type checking
make test      # Run tests
```

### Docker Commands
```bash
make setup-env    # Create .env file from .env.example
make dev          # Run services with auto env setup
make docker-up    # Start services
make docker-up-d  # Start services in detached mode
make docker-down  # Stop services
make clean        # Clean up containers and .env file
```

### Running Tests
```bash
# Run all tests
make test

# Run tests with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api.py -v
```

### Project Structure
```
data-transformer/
├── app/                    # Main application code
│   ├── api/               # API endpoints
│   ├── auth.py            # Authentication logic
│   ├── exceptions.py      # Custom exceptions
│   ├── main.py            # FastAPI app entry point
│   ├── models.py          # Pydantic models
│   ├── rate_limit.py      # Rate limiting logic
│   ├── redis.py           # Redis connection
│   ├── transform.py       # Transformation logic
│   └── utils.py           # Utility functions
├── tests/                 # Test suite
│   ├── conftest.py        # Test configuration
│   ├── test_api.py        # API tests
│   ├── test_transform.py  # Transformation tests
│   └── utils.py           # Test utilities
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Development dependencies
├── docker-compose.yml     # Docker Compose configuration
├── Dockerfile            # Docker image definition
└── Makefile              # Development commands
```

## Troubleshooting

### Redis Connection Issues
If you encounter Redis connection errors:

1. **Check if Redis is running**:
   ```bash
   docker compose ps
   ```

2. **Check Redis logs**:
   ```bash
   docker compose logs redis
   ```

3. **Test Redis connection**:
   ```bash
   python test_redis_connection.py
   ```

4. **Check API health**:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8000/health/redis
   ```

5. **Restart services**:
   ```bash
   make docker-down
   make docker-up
   ```

### Common Issues
- **"Connection refused"**: Redis container not ready - wait for health checks
- **"Authentication error"**: Check API_KEY in .env file
- **"Rate limit exceeded"**: Wait or set DISABLE_RATE_LIMIT=true for testing
