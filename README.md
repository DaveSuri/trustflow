# TrustFlow

UPI-Native Escrow & Dispute Infrastructure for India

## Overview

TrustFlow is a contractual workflow engine that provides escrow facilitation and dispute resolution for service contracts in India. It uses UPI for payments, bank escrow for fund safety, and blockchain for state enforcement and immutable logs.

## Architecture

- **Frontend**: React + TypeScript (Vite)
- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **Blockchain**: Polygon
- **Cache/Jobs**: Redis + Celery (optional for MVP)
- **Storage**: Local filesystem (MVP), S3-compatible (production)

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for frontend development)
- Python 3.11+ (for backend development)

### Setup

1. Clone the repository
2. Copy `.env.example` to `.env` in the backend directory and configure:
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env with your configuration
   ```
3. Start infrastructure services:
   ```bash
   docker-compose up -d db redis
   ```
4. Set up backend:
   ```bash
   cd backend
   pip install -r requirements.txt
   alembic upgrade head
   uvicorn app.main:app --reload
   ```
5. Set up frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

### Development

- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000

## Project Structure

```
TrustFlow/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes
│   │   ├── core/             # Config, security, dependencies
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   ├── blockchain/       # Polygon integration
│   │   ├── integrations/     # Bank API, storage
│   │   └── main.py           # FastAPI app entry
│   ├── contracts/            # Solidity smart contracts
│   └── alembic/              # Database migrations
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API clients
│   │   ├── store/            # State management
│   │   └── types/            # TypeScript types
└── docker-compose.yml
```

## Features

- **Deal Management**: Create, accept, and manage service contracts
- **UPI Payment Integration**: Bank escrow with UPI payments
- **Milestone Tracking**: Multi-milestone deals with auto-approval
- **Dispute Resolution**: Structured dispute system with evidence management
- **Arbitration Workflow**: Manual arbitration with blockchain logging
- **Evidence Management**: File/URL/chat log evidence with Merkle root anchoring
- **Admin Dashboard**: Oversight, analytics, and reconciliation

## API Endpoints

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get token
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/deals` - Create deal (Client only)
- `GET /api/v1/deals` - List deals
- `GET /api/v1/deals/{id}` - Get deal details
- `POST /api/v1/deals/{id}/accept` - Accept deal (Provider)
- `POST /api/v1/payments/deals/{id}/fund` - Fund deal
- `POST /api/v1/payments/webhook` - Bank payment webhook
- `GET /api/v1/deals/{id}/milestones` - List milestones
- `POST /api/v1/deals/{id}/milestones/{id}/submit` - Submit milestone
- `POST /api/v1/deals/{id}/milestones/{id}/approve` - Approve milestone
- `POST /api/v1/disputes/{dispute_id}/evidence` - Submit evidence
- `GET /api/v1/arbitrations/queue` - Get dispute queue (Arbitrator)
- `POST /api/v1/arbitrations/{id}/decide` - Issue decision (Arbitrator)
- `GET /api/v1/admin/analytics` - Get analytics (Admin)

See `/docs` for full API documentation.

## Blockchain Integration

Smart contracts are deployed on Polygon:
- **DealContract**: Tracks deal state changes
- **EvidenceContract**: Anchors evidence Merkle roots
- **ArbitrationContract**: Logs arbitration decisions

Contracts are in `backend/contracts/`. Deploy with:
```bash
cd backend/contracts
npm install
npm run deploy:mumbai  # For testnet
```

## Database Migrations

Create a new migration:
```bash
cd backend
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## Testing

Run backend tests:
```bash
cd backend
pytest
```

## License

Proprietary
