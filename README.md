# Banking API – FastAPI, PostgreSQL & CI/CD

![CI Status](https://github.com/VinaykumarDokku/Banking-cicd/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue)
![Coverage](https://img.shields.io/badge/Coverage-91.16%25-brightgreen)
![Tests](https://img.shields.io/badge/Tests-24%20Passed-brightgreen)

## Project Overview

A RESTful banking backend application built using Python,
FastAPI, PostgreSQL, and SQLAlchemy.

The application supports customer management, deposits,
withdrawals, money transfers, and transaction history.

The project includes automated testing, database migrations,
Docker containerization, and GitHub Actions CI.

## Features

- Customer creation and retrieval
- Bank account balance management
- Money deposits and withdrawals
- Customer-to-customer money transfers
- Transaction history
- Request validation using Pydantic
- PostgreSQL database integration
- SQLAlchemy ORM
- Alembic database migrations
- Automated unit and integration tests
- Minimum 90% test coverage requirement
- Ruff linting and formatting
- Docker and Docker Compose
- GitHub Actions continuous integration
- Interactive Swagger API documentation

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Programming language |
| FastAPI | REST API framework |
| PostgreSQL 16 | Relational database |
| SQLAlchemy | Object relational mapping |
| Pydantic | Data validation |
| Alembic | Database migrations |
| Pytest | Automated testing |
| Ruff | Code quality |
| Docker | Containerization |
| GitHub Actions | Continuous integration |

## System Architecture

```mermaid
flowchart TD
    A[Client / Swagger UI] --> B[FastAPI REST API]
    B --> C[Pydantic Validation]
    C --> D[Banking Business Logic]
    D --> E[SQLAlchemy ORM]
    E --> F[(PostgreSQL Database)]
    G[Alembic] --> F
    H[GitHub Actions] --> I[Pytest and Coverage]
    H --> J[Ruff Code Quality]
    H --> K[Docker Build]
```

## Project Structure

```text
Banking-cicd/
├── .github/
│   └── workflows/
│       └── ci.yml
├── alembic/
│   ├── versions/
│   └── env.py
├── tests/
│   ├── conftest.py
│   ├── test_transactions.py
│   ├── test_transfers.py
│   └── test_transfer_integration.py
├── main.py
├── database.py
├── models.py
├── schemas.py
├── alembic.ini
├── compose.yaml
├── Dockerfile
├── requirements.txt
├── ruff.toml
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Git
- Docker Desktop
- Docker Compose
- Python 3.11

### Clone Repository

```bash
git clone https://github.com/VinaykumarDokku/Banking-cicd.git
cd Banking-cicd
```

### Environment Configuration

Create a local `.env` file with the PostgreSQL
credentials and DATABASE_URL required by the application.

Do not commit database passwords or production secrets.

### Start Application

```bash
docker compose up --build -d
```

### Database Migrations

```bash
docker compose run --rm api alembic upgrade head
```

### API Documentation

Swagger UI:

http://localhost:8007/docs

ReDoc:

http://localhost:8007/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Root endpoint |
| GET | /customers | List customers |
| POST | /customers | Create customer |
| GET | /customers/{customer_id} | Retrieve customer |
| POST | /customers/{customer_id}/deposit | Deposit money |
| POST | /customers/{customer_id}/withdraw | Withdraw money |
| GET | /customers/{customer_id}/transactions | Transaction history |
| POST | /transfers | Transfer money |

## Automated Testing

Run the test suite:

```bash
docker compose run --rm -v "$PWD:/app" api python -m pytest tests/ -v
```

Run tests with coverage:

```bash
docker compose run --rm -v "$PWD:/app" api python -m pytest tests/ \
  --cov=main \
  --cov=models \
  --cov=schemas \
  --cov=database \
  --cov-report=term-missing \
  --cov-fail-under=90
```

### Latest Local Test Results

| Metric | Result |
|---|---|
| Passed tests | 24 |
| Failed tests | 0 |
| Warnings | 1 |
| Total coverage | 91.16% |
| Required coverage | 90% |

## Code Quality

```bash
docker compose run --rm -v "$PWD:/app" api ruff check .
```

```bash
docker compose run --rm -v "$PWD:/app" api ruff format --check .
```

## CI Pipeline

The GitHub Actions workflow performs:

1. Repository checkout
2. Python environment setup
3. PostgreSQL service initialization
4. Dependency installation
5. Automated testing
6. Minimum 90% coverage enforcement
7. Ruff linting and formatting
8. Docker image build

## Future Enhancements

- JWT authentication
- Role-based access control
- Transaction idempotency
- Concurrent transaction protection
- Redis caching
- API rate limiting
- Structured application logging
- Prometheus and Grafana monitoring
- AWS cloud deployment
- React banking dashboard

## Author

Vinay Kumar Dokku

GitHub: https://github.com/VinaykumarDokku

## Disclaimer

This project is intended for educational and portfolio
purposes. It is not a production-ready banking system.
