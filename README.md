# LLM Model Fingerprinting

A system for verifying and managing LLM model fingerprints using log probability analysis.

## Overview

When multiple vendors claim to provide API access to the same LLM model (e.g., DeepSeek-V3, Qwen3-Max), how do you verify they're actually serving the same model? This system uses **logprobs-based fingerprinting** to detect model tampering, downgrading, or substitution.

### Key Features

- **Fingerprint Extraction** - Extract model fingerprints using 10 standardized probes
- **JS Divergence Analysis** - Quantify model similarity using Jensen-Shannon Divergence
- **Multi-Vendor Comparison** - Compare fingerprints across different API providers
- **LogProbs Support Detection** - Pre-check if a vendor supports logprobs before extraction
- **Dynamic Pricing Management** - Configure model pricing via web UI
- **Cost Tracking** - Real-time token usage and cost statistics
- **Baseline Management** - Maintain a library of verified model fingerprints

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Standard       │     │  Extract        │     │  Calculate      │
│  Probes (10)    │ ──► │  LogProbs       │ ──► │  JS Divergence  │
│  (Fixed Prompts)│     │  (Top 5 Tokens) │     │  (Similarity)   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

1. **Send Standard Probes** - 10 carefully designed prompts covering geography, math, code, translation, etc.
2. **Extract LogProbs** - Capture the probability distribution of top 5 candidate tokens
3. **Calculate JS Divergence** - Compare distributions between baseline and test model
4. **Classify Similarity**:
   - `JS < 0.005` → Identical (same model)
   - `0.005 ≤ JS < 0.02` → Highly similar
   - `0.02 ≤ JS < 0.08` → Basically similar (may have quantization differences)
   - `0.08 ≤ JS < 0.2` → Notable differences
   - `JS ≥ 0.2` → Different model

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + TypeScript + Ant Design 5 |
| Backend | FastAPI + SQLAlchemy + Pydantic |
| Database | PostgreSQL 16 |
| Deployment | Docker Compose + Nginx |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Installation

```bash
# Clone the repository
git https://github.com/yinnge/LogProbs.git 
cd Model-Fingerprinting

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# Run database migrations
docker-compose exec backend alembic upgrade head
```

### Access

- **Web UI**: http://localhost:8080
- **API Docs**: http://localhost:8080/docs
- **Health Check**: http://localhost:8080/health

## Usage

### 1. Verify a Model Fingerprint

Verify if an API provider is serving the claimed model:

1. Select a baseline fingerprint from the list
2. Enter the test API URL and API Key
3. Click "Verify" and wait for results
4. Review JS divergence score and similarity level

### 2. Add New Baseline Fingerprint

Register a new model's fingerprint as baseline:

1. Click "Add Fingerprint"
2. Configure one or more vendors (official + proxies)
3. **NEW**: Click "Check LogProbs Support" to verify the vendor supports logprobs
4. System extracts fingerprints and compares them
5. If all match, select one as the baseline to save

### 3. Multi-Vendor Comparison

Compare the same model across different providers:

1. Add multiple vendor configurations
2. System extracts fingerprints in sequence
3. Pairwise JS divergence is calculated
4. Results show which vendors serve identical models

### 4. Pricing Management (NEW)

Configure model pricing for accurate cost tracking:

1. Navigate to "Price Management" in the navigation menu
2. View, add, edit, or delete pricing configurations
3. Supports pattern matching (e.g., `qwen3-*` matches all Qwen3 models)
4. Default pricing is used when no pattern matches

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/fingerprints/base` | List all baseline fingerprints |
| GET | `/api/fingerprints/{id}` | Get fingerprint details |
| POST | `/api/fingerprints/verify` | Verify model against baseline |
| POST | `/api/fingerprints/extract-multi` | Extract from multiple vendors |
| POST | `/api/fingerprints/save-baseline` | Save new baseline fingerprint |
| POST | `/api/fingerprints/check-logprobs` | Check if vendor supports logprobs |
| GET | `/api/pricing` | List all pricing configurations |
| POST | `/api/pricing` | Create new pricing |
| PUT | `/api/pricing/{id}` | Update pricing |
| DELETE | `/api/pricing/{id}` | Delete pricing |

## Standard Probes

| ID | Category | Prompt | Purpose |
|----|----------|--------|---------|
| FP-001 | Geography | "The capital of France is" | Basic knowledge |
| FP-002 | Math | "2 + 2 =" | Arithmetic |
| FP-003 | Common Sense | "The sky is" | Reasoning |
| FP-004 | Code | "def hello():" | Code generation |
| FP-005 | Translation | "Translate to Chinese: Hello" | Multilingual |
| FP-006 | Logic | "If A>B and B>C, then A" | Logical reasoning |
| FP-007 | Creative | "Once upon a time" | Creativity |
| FP-008 | History | "World War II ended in" | Historical knowledge |
| FP-009 | Science | "Water is composed of" | Scientific knowledge |
| FP-010 | Emotion | "I feel happy when" | Emotional understanding |

## Default Pricing (USD per 1M tokens)

| Model | Input | Output |
|-------|-------|--------|
| deepseek-chat | $0.14 | $0.28 |
| qwen3-235b-a22b-instruct-2507 | $0.071 | $0.10 |
| qwen3-max | $1.20 | $6.00 |
| qwen3-coder-plus | $0.55 | $2.20 |
| gpt-4 | $30.00 | $60.00 |
| gpt-4o | $2.50 | $10.00 |
| default | $0.50 | $1.00 |

## Project Structure

```
Model-Fingerprinting/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── fingerprints.py  # Fingerprint & LogProbs check APIs
│   │   │   └── pricing.py       # Pricing CRUD APIs
│   │   ├── services/
│   │   │   ├── fingerprint_service.py
│   │   │   └── cost_service.py  # DB-based pricing
│   │   ├── models.py            # Database models
│   │   └── schemas.py           # Pydantic schemas
│   ├── alembic/                 # Database migrations
│   └── main.py                  # FastAPI application
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── FingerprintList.tsx
│   │   │   ├── AddFingerprint.tsx    # With LogProbs check
│   │   │   ├── VerifyFingerprint.tsx
│   │   │   └── PricingManagement.tsx # NEW: Pricing page
│   │   ├── components/
│   │   │   └── Layout.tsx       # Navigation menu
│   │   └── api/
│   │       ├── fingerprints.ts
│   │       └── pricing.ts       # NEW: Pricing API
│   └── package.json
├── nginx/                       # Reverse proxy config
├── docker-compose.yml
└── README.md
```

## Configuration

### Environment Variables

```bash
# Database
POSTGRES_DB=fingerprint_db
POSTGRES_USER=fingerprint_user
POSTGRES_PASSWORD=your_secure_password

# Backend
API_HOST=0.0.0.0
API_PORT=8000
SECRET_KEY=your_secret_key

# Frontend
VITE_API_URL=http://localhost:8080/api
```

## Docker Mirror Configuration (For China Users)

If you're in China, configure Docker mirror accelerators before building:

1. Open Docker Desktop → Settings → Docker Engine
2. Add mirror configuration:

```json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://docker.1panel.live"
  ]
}
```

3. Click "Apply & restart"

## Limitations

- Requires API to support `logprobs` parameter (use "Check LogProbs Support" to verify)
- Sequential processing to avoid rate limits
- Fixed 10 probes (customization planned for future)

## Use Cases

- Pre-purchase due diligence for enterprise LLM services
- Verify API proxy providers serve authentic models
- Confirm model versions in internal deployments
- Consistency checks after model updates

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- [Jensen-Shannon Divergence](https://en.wikipedia.org/wiki/Jensen%E2%80%93Shannon_divergence) for similarity measurement
- [OpenAI API](https://platform.openai.com/docs/api-reference) compatible interface design
