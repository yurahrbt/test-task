# FastAPI Address Recognition API

A FastAPI application that provides address recognition functionality using ShipEngine's address-recognition API. This API extracts structured address data from unstructured text.

## Features

- Parse addresses from unstructured text
- Extract recipient name, address lines, city, state, postal code, and more
- Support for United States, Canada, Australia, New Zealand, United Kingdom, and Ireland
- Optional pre-filled address fields for partial parsing

## Setup

### Prerequisites

- Python 3.13+
- ShipEngine API key

### Installation

1. Install dependencies:
```bash
uv sync
```

2. Create a `.env` file in the project root:
```env
SHIPENGINE_API_KEY=your_api_key_here
SHIPENGINE_BASE_URL=https://api.shipengine.com
APP_NAME=FastAPI Address Recognition
DEBUG=false
LOG_LEVEL=INFO

# Database Configuration
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=address_recognition

# Redis Configuration (for ARQ worker)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
```

**Note:** When using Docker Compose, the database host should be `db` and Redis host should be `redis` (service names) instead of `localhost`.

### Database Setup

Before running the application, you need to set up the database:

1. **Using Docker Compose (Recommended):**
```bash
# Start PostgreSQL database
docker-compose up -d db

# Wait for database to be ready, then run migrations
uv run alembic upgrade head
```

2. **Manual PostgreSQL Setup:**
   - Install and start PostgreSQL
   - Create database: `CREATE DATABASE address_recognition;`
   - Update `.env` with your database credentials
   - Run migrations: `uv run alembic upgrade head`

### Running the Application

**Important:** Always run commands from the project root directory (where `pyproject.toml` is located).

**For development (separate processes):**
```bash
# Terminal 1 - FastAPI application
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

# Terminal 2 - ARQ worker with health server
python -m src.scripts.worker --with-health-server
```

**For production or full integration testing:**
```bash
# Run both services with Docker Compose
docker-compose up --build
```

The API will be available at `http://localhost:8001`
The worker health check at `http://localhost:8002/health`

### Running with Docker

**Build and run with Docker Compose:**
```bash
docker-compose up --build
```

**Or build and run manually:**
```bash
# Build the image
docker build -t fastapi-address-recognition .

# Run the container
docker run -p 8001:8001 --env-file .env fastapi-address-recognition
```

The API will be available at `http://localhost:8001`

## Database Migrations

To create a new migration:
```bash
uv run alembic revision --autogenerate -m "Description of changes"
```

To apply migrations:
```bash
uv run alembic upgrade head
```

To rollback migrations:
```bash
uv run alembic downgrade -1
```

## API Documentation

Once the server is running, you can access:
- Interactive API docs: `http://localhost:8001/docs`
- Alternative docs: `http://localhost:8001/redoc`

## Health Checks

The application provides several health check endpoints:
- `GET /health` - Basic API health check
- `GET /health/worker` - ARQ worker health check
- `GET /health/full` - Full health check including worker and Redis connectivity

## Usage

### Parse Address from Text (and save to database)

**Endpoint:** `POST /api/v1/addresses/recognize`

This endpoint:
1. Calls ShipEngine API to recognize the address
2. Saves the recognized address to PostgreSQL database within a transaction
3. Returns the recognized address

**Request Body:**
```json
{
  "text": "Margie McMiller 3800 North Lamar suite 200 Austin TX 78652"
}
```

**Response:**
```json
{
  "score": 0.9122137426845613,
  "address": {
    "name": "Margie McMiller",
    "address_line1": "3800 North Lamar",
    "address_line2": "Suite 200",
    "city_locality": "Austin",
    "state_province": "TX",
    "postal_code": "78652",
    "address_residential_indicator": "unknown"
  },
  "entities": []
}
```

### Parse with Pre-filled Address Fields

You can optionally provide already-known address values:

```json
{
  "text": "3800 North Lamar suite 200",
  "address": {
    "name": "Margie McMiller",
    "city_locality": "Austin",
    "state_province": "TX",
    "country_code": "US"
  }
}
```

### Get Address by ID

**Endpoint:** `GET /api/v1/addresses/{address_id}`

Retrieve a saved address from the database.

### Get All Addresses

**Endpoint:** `GET /api/v1/addresses?skip=0&limit=100&country_code=US`

Get all addresses with optional filters:
- `skip`: Number of records to skip (pagination)
- `limit`: Maximum number of records to return
- `country_code`: Filter by country code

### Delete Address

**Endpoint:** `DELETE /api/v1/addresses/{address_id}`

Delete an address from the database.

## Project Structure

```
src/app/
├── api/v1/          # API endpoints
│   └── addresses.py # Address CRUD endpoints
├── core/            # Core utilities and configurations
│   ├── db/          # Database connection and session management
│   ├── config.py   # Application configuration
│   └── logger.py    # Logger with database handler
├── models/          # SQLAlchemy models
│   ├── address.py   # Address model
│   └── log.py       # Log model
├── crud/            # CRUD operations
│   ├── address.py   # Address CRUD
│   └── log.py       # Log CRUD
├── schemas/         # Pydantic schemas
└── main.py          # Application entry point
```

## Features

- ✅ **Async PostgreSQL** with SQLAlchemy and asyncpg
- ✅ **ARQ Background Workers** - Async task queue for background jobs (saving logs)
- ✅ **Database Logging** - All application logs are saved to PostgreSQL via ARQ
- ✅ **CRUD Operations** - Create and search operations for addresses
- ✅ **Transactions** - All database operations use transactions with rollback on errors
- ✅ **Database Migrations** - Alembic for schema management
- ✅ **End-to-End Flow** - From API request to database storage

## Supported Countries

- United States
- Canada
- Australia
- New Zealand
- United Kingdom
- Ireland

