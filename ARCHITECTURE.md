# Flux Finance Backend Architecture

## Overview

Flux Finance is a digital banking platform backend designed for freelancers and small business owners. The system provides core banking functionality including transaction management, payment processing, virtual cards, and invoicing.

## Technology Stack

| Component | Technology |
|-----------|------------|
| Framework | FastAPI 0.109 |
| Database | PostgreSQL 15 |
| ORM | SQLAlchemy 2.0 (async) |
| Database Driver | asyncpg |
| Validation | Pydantic v2 |
| Authentication | JWT (python-jose) |
| Password Hashing | bcrypt (passlib) |
| Cache/Session | Redis |
| Migrations | Alembic |
| Testing | pytest + pytest-asyncio |
| Containerization | Docker + Docker Compose |

## Architecture Pattern

The backend follows a **Layered Architecture** pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                      API Layer                               │
│  (FastAPI endpoints, request/response handling, validation)  │
├─────────────────────────────────────────────────────────────┤
│                    Service Layer                             │
│         (Business logic, orchestration, transactions)        │
├─────────────────────────────────────────────────────────────┤
│                  Repository Layer                            │
│          (Data access, queries, abstractions)                │
├─────────────────────────────────────────────────────────────┤
│                    Model Layer                               │
│            (ORM models, database schema)                     │
└─────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
flux-finance-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Settings and environment configuration
│   │
│   ├── api/                    # API Layer
│   │   ├── deps.py             # Dependency injection (database, auth)
│   │   └── v1/
│   │       ├── router.py       # Route aggregation
│   │       ├── endpoints/      # Request handlers
│   │       │   ├── auth.py
│   │       │   ├── dashboard.py
│   │       │   ├── transactions.py
│   │       │   ├── payments.py
│   │       │   ├── cards.py
│   │       │   ├── invoices.py
│   │       │   └── users.py
│   │       └── schemas/        # Pydantic models (input/output)
│   │           ├── auth.py
│   │           ├── dashboard.py
│   │           ├── transaction.py
│   │           ├── payment.py
│   │           ├── card.py
│   │           ├── invoice.py
│   │           └── user.py
│   │
│   ├── core/                   # Core utilities
│   │   ├── security.py         # JWT, password hashing
│   │   ├── exceptions.py       # Custom exception classes
│   │   ├── middleware.py       # Request/response middleware
│   │   └── constants.py        # Application constants
│   │
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── base.py             # Base model, mixins, session
│   │   ├── user.py
│   │   ├── account.py
│   │   ├── transaction.py
│   │   ├── category.py
│   │   ├── payment.py
│   │   ├── virtual_card.py
│   │   └── invoice.py
│   │
│   ├── repositories/           # Data access layer
│   │   ├── base.py             # Generic repository
│   │   ├── user.py
│   │   ├── account.py
│   │   ├── transaction.py
│   │   ├── payment.py
│   │   ├── card.py
│   │   └── invoice.py
│   │
│   ├── services/               # Business logic layer
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── transaction.py
│   │   ├── payment.py
│   │   ├── card.py
│   │   └── invoice.py
│   │
│   └── utils/                  # Helper utilities
│       ├── pagination.py
│       ├── validators.py
│       └── date_utils.py
│
├── migrations/                 # Alembic database migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│
├── tests/                      # Test suite
│   ├── conftest.py             # Fixtures
│   ├── test_auth.py
│   ├── test_dashboard.py
│   └── test_transactions.py
│
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── scripts/
│   └── init_db.py
│
├── requirements.txt
├── alembic.ini
├── .env.example
└── .gitignore
```

## Data Model

### Entity Relationship Diagram

```
┌──────────────┐       ┌──────────────┐
│     User     │  1:1  │    Account   │
├──────────────┤───────├──────────────┤
│ id           │       │ id           │
│ email        │       │ user_id  (FK)│
│ password_hash│       │ balance      │
│ full_name    │       │ available_   │
│ business_name│       │   balance    │
│ user_type    │       │ currency     │
│ is_active    │       └──────┬───────┘
│ created_at   │              │
│ updated_at   │              │ 1:N
└──────────────┘              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
      ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
      │ Transaction  │ │ VirtualCard  │ │   Payment    │
      ├──────────────┤ ├──────────────┤ ├──────────────┤
      │ id           │ │ id           │ │ id           │
      │ account_id(FK)│ │ account_id(FK)│ │ sender_account_id(FK)
      │ category_id(FK)│ │ card_number_ │ │ recipient_   │
      │ amount       │ │   hash       │ │ account_id(FK)│
      │ type         │ │ last_four    │ │ amount       │
      │ description  │ │ spending_    │ │ status       │
      │ transaction_ │ │   limit      │ │ reference    │
      │   date       │ │ current_     │ │ scheduled_at │
      │ status       │ │   spending   │ │ completed_at │
      │ is_deleted   │ │ is_active    │ └──────────────┘
      └──────────────┘ │ expires_at   │
                       │ is_deleted   │
                       └──────────────┘

┌──────────────┐       ┌──────────────┐
│   Category   │       │   Invoice    │
├──────────────┤       ├──────────────┤
│ id           │       │ id           │
│ name         │       │ user_id  (FK)│
│ type         │       │ invoice_number│
│ icon         │       │ client_name  │
│ is_tax_      │       │ client_email │
│   deductible │       │ amount       │
│ user_id  (FK)│       │ description  │
│ is_default   │       │ status       │
└──────────────┘       │ due_date     │
                       │ paid_at      │
                       └──────────────┘
```

### Model Descriptions

| Model | Description |
|-------|-------------|
| **User** | Platform user (freelancer or business owner) |
| **Account** | Financial account linked to user (1:1) |
| **Transaction** | Income or expense record with categorization |
| **Category** | Transaction categories (default + user-defined) |
| **Payment** | Money transfers between accounts |
| **VirtualCard** | Virtual debit cards for online spending |
| **Invoice** | Payment requests from clients |

## API Endpoints

### Authentication (`/api/v1/auth`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Create new user account |
| POST | `/login` | Authenticate and receive tokens |

### Dashboard (`/api/v1/dashboard`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/stats` | Quick stats and cash flow overview |

### Transactions (`/api/v1/transactions`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List transactions (paginated, filterable) |
| POST | `/` | Create new transaction |
| GET | `/{id}` | Get transaction details |
| PUT | `/{id}` | Update transaction |
| PATCH | `/{id}/categorize` | Assign category |
| DELETE | `/{id}` | Soft delete transaction |

### Payments (`/api/v1/payments`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/send` | Send money to recipient |
| POST | `/request` | Request payment from client |
| GET | `/` | List payments (sent/received) |

### Virtual Cards (`/api/v1/cards`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List user's virtual cards |
| POST | `/` | Create new virtual card |
| GET | `/{id}` | Get card details |
| PUT | `/{id}/limit` | Update spending limit |
| DELETE | `/{id}` | Deactivate/delete card |

### Invoices (`/api/v1/invoices`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List invoices (filterable by status) |
| POST | `/` | Create new invoice |
| GET | `/{id}` | Get invoice details |
| PUT | `/{id}` | Update invoice |
| PATCH | `/{id}/mark-paid` | Mark as paid |
| PATCH | `/{id}/cancel` | Cancel invoice |

### Users (`/api/v1/users`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/me` | Get current user profile |
| PUT | `/me` | Update current user profile |

## Authentication & Security

### JWT Token Flow

```
┌─────────┐                    ┌─────────────┐
│  Client │                    │    API      │
└────┬────┘                    └──────┬──────┘
     │                                │
     │  POST /auth/login              │
     │  {email, password}             │
     │───────────────────────────────>│
     │                                │
     │                                │ Verify credentials
     │                                │ Generate tokens
     │                                │
     │  {access_token, refresh_token} │
     │<───────────────────────────────│
     │                                │
     │  GET /transactions             │
     │  Authorization: Bearer <token> │
     │───────────────────────────────>│
     │                                │
     │                                │ Validate token
     │                                │ Extract user_id
     │                                │ Process request
     │                                │
     │  {transactions...}             │
     │<───────────────────────────────│
```

### Security Measures

1. **Password Storage**: bcrypt hashing via passlib
2. **JWT Tokens**: RS256/HS256 signed tokens with expiration
3. **Token Types**: 
   - Access token: 30 minutes default
   - Refresh token: 7 days default
4. **CORS**: Configurable allowed origins
5. **Input Validation**: Pydantic schemas for all inputs

## Database Configuration

### Connection Pool

```python
DATABASE_POOL_SIZE = 5      # Concurrent connections
DATABASE_MAX_OVERFLOW = 10  # Additional connections during peak
```

### Async Session Management

```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

## Error Handling

### Exception Hierarchy

```python
AppException (base)
├── NotFoundException        # 404 - Resource not found
├── ConflictException        # 409 - Duplicate/conflict
├── BadRequestException      # 400 - Invalid request
├── UnauthorizedException    # 401 - Authentication failed
├── ForbiddenException       # 403 - Permission denied
└── InsufficientFundsException  # 400 - Balance too low
```

### Response Format

```json
{
  "detail": "Error message description"
}
```

## Dependency Injection

FastAPI's dependency injection system wires components together:

```python
@router.get("/transactions")
async def list_transactions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = TransactionService(db)
    return await service.get_transactions(current_user)
```

## Testing Strategy

### Test Structure

```
tests/
├── conftest.py         # Shared fixtures
├── test_auth.py        # Authentication tests
├── test_dashboard.py   # Dashboard endpoint tests
└── test_transactions.py # Transaction CRUD tests
```

### Test Configuration

- Uses separate test database (`flux_finance_test`)
- Async test execution with `pytest-asyncio`
- Database tables created/dropped per test
- HTTP client via `httpx.AsyncClient`

## Deployment

### Docker Compose (Development)

```yaml
services:
  api:      # FastAPI application
  db:       # PostgreSQL 15
  redis:    # Redis for caching/sessions
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `REDIS_URL` | Redis connection string | Required |
| `SECRET_KEY` | JWT signing key | Required |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |
| `DEBUG` | Enable debug mode | `false` |
| `ENVIRONMENT` | Deployment environment | `development` |

## Future Considerations

### Phase 2 Enhancements
- Celery task queue for background jobs
- OAuth2 integration (Google, LinkedIn)
- Webhook notifications
- Audit logging

### Phase 3 Enhancements
- Multi-currency support
- Bank account integration (Plaid)
- Recurring transactions
- Financial reporting exports

## Development Workflow

### Initial Setup

```bash
# Create virtual environment
python -m venv flux_finance
source flux_finance/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Start services
docker-compose -f docker/docker-compose.yml up -d

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload
```

### Running Tests

```bash
pytest -v
```

### Creating Migrations

```bash
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```
