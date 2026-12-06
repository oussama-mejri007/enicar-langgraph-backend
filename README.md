<p align="center">
  <img src="docs/assets/banner.svg" alt="ENICar LangGraph Backend Banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+"/>
  <img src="https://img.shields.io/badge/FastAPI-REST%20API-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/LangGraph-Agent%20Runtime-0F172A?style=for-the-badge&logo=langchain&logoColor=white" alt="LangGraph"/>
  <img src="https://img.shields.io/badge/PostgreSQL-pgvector-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL + pgvector"/>
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge" alt="MIT License"/>
  <img src="https://img.shields.io/badge/Author-Oussama%20Mejri%20(ENICarthage)-0EA5E9?style=for-the-badge" alt="ENICarthage"/>
</p>

# ENICar LangGraph Backend

A production-shaped Python backend for **LangGraph AI agents** built with **FastAPI**, **PostgreSQL + pgvector**, Bearer API-key authentication, persistent multi-turn conversation memory, **Alembic** migrations, **Docker**, and automated **pytest / Ruff / MyPy** quality gates.

Developed and maintained by **Oussama Mejri**, engineering student at **ENICarthage** (*École Nationale d'Ingénieurs de Carthage*).

---

## Contents

- [Quickstart](#quickstart)
- [Capabilities](#capabilities)
- [Architecture](#architecture)
- [Customize Your Agent](#customize-your-agent)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Database Schema](#database-schema)
- [Configuration](#configuration)
- [License](#license)
- [Author](#author)

---

## Quickstart

### 1. Clone and configure

```bash
git clone https://github.com/oussama-mejri007/enicar-langgraph-backend.git
cd enicar-langgraph-backend
cp .env.example .env
```

Set the required values in `.env`:

```dotenv
GROQ_API_KEY=gsk-...
POSTGRES_PASSWORD=localdev
```

### 2. Install, migrate, and boot

```bash
make install
make up
make migrate
make create-key NAME="local-dev" ROLE="admin"
make dev
```

Call the authenticated agent endpoint using the generated API key:

```bash
curl -X POST http://localhost:8000/v1/agent/run \
  -H "Authorization: Bearer <your-api-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "demo-1",
    "message": "What makes a reliable production AI agent?"
  }'
```

Interactive OpenAPI documentation is available at `http://localhost:8000/docs` (in `development` mode). See [docs/build-your-first-agent.md](docs/build-your-first-agent.md) for a step-by-step walkthrough.

---

## Capabilities

| Capability | Implementation |
|---|---|
| Agent Orchestration | Explicit LangGraph tool-calling loop (`app/graph/`) with replaceable nodes, state, tools, and edges |
| REST API | Typed FastAPI routes, Pydantic v2 contracts, OpenAPI docs, and structured error envelopes |
| Conversation Memory | Tenant-isolated sessions and message history persisted in PostgreSQL |
| Vector / RAG Ready | `pgvector` extension enabled in the initial Alembic migration + retrieval seam in `tools.py` |
| Authentication | Revocable Bearer API keys (`bcrypt` hashed in PostgreSQL) with `admin` / `user` roles |
| Operations | Liveness/readiness probes (`/health`, `/health/detailed`), request IDs, structured JSON logs, Docker & Gunicorn |
| Quality Gates | `pytest`, `ruff`, `mypy --strict`, and GitHub Actions CI |

---

## Architecture

```mermaid
flowchart LR
    Client["Client / Frontend UI"] --> API["FastAPI + Pydantic v2"]
    API --> Auth["API-Key Auth + Tenant Context"]
    Auth --> Service["AgentService"]
    Service --> History[("PostgreSQL\nsessions + messages")]
    Service --> Graph["LangGraph Runtime"]
    Graph --> LLM["OpenAI Chat Model"]
    LLM -->|"tool call"| Tools["LangChain Tools"]
    Tools --> LLM
    Graph --> Retrieval["Retrieval Extension Point"]
    Retrieval -. "optional" .-> Vector[("pgvector\ndocuments table")]
```

FastAPI handles transport and middleware (`AuthMiddleware`, `LoggingMiddleware`), `AgentService` manages session persistence and history loading, and LangGraph owns the multi-step reasoning and tool-calling loop.

---

## Customize Your Agent

Agent behavior is isolated inside four focused files under `app/graph/`:

| File | Purpose |
|---|---|
| `app/graph/state.py` | Defines the typed state passed across graph nodes |
| `app/graph/nodes.py` | Implements reasoning, retrieval, validation, or routing nodes |
| `app/graph/tools.py` | Registers LangChain tools and retrieval hooks |
| `app/graph/graph.py` | Connects nodes, conditional branches, and tool cycles |

---

## Project Structure

```text
enicar-langgraph-backend/
├── app/
│   ├── main.py                  # FastAPI app factory, lifespan, middleware & routers
│   ├── config.py                # Typed Pydantic settings configuration
│   ├── graph/                   # LangGraph state, nodes, tools & graph wiring
│   ├── routers/                 # /v1/agent, /v1/keys & /health endpoints
│   ├── services/                # Agent execution & API-key management
│   ├── db/                      # PostgreSQL pool & parameterized SQL queries
│   ├── middleware/              # Bearer auth & structured JSON logging
│   └── models/                  # Pydantic request/response schemas
├── docs/
│   ├── assets/banner.svg        # Project header banner
│   └── build-your-first-agent.md
├── migrations/                  # Alembic database migrations (with pgvector)
├── scripts/                     # API key & health check utilities
├── tests/                       # Router, service & graph tests
├── docker-compose.yml           # PostgreSQL + pgvector service
├── Dockerfile                   # Production Gunicorn/Uvicorn image
├── Makefile                     # Developer workflow commands
├── pyproject.toml               # Dependencies, Ruff & MyPy strict config
└── LICENSE                      # MIT License (Oussama Mejri)
```

---

## API Reference

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `POST` | `/v1/agent/run` | User / Admin key | Run the LangGraph agent for a `session_id` and `message` |
| `GET` | `/v1/agent/sessions/{session_id}` | User / Admin key | Retrieve conversation history for a session |
| `POST` | `/v1/keys` | Admin key | Issue a new revocable API key |
| `DELETE` | `/v1/keys/{key_id}` | Admin key | Revoke an API key |
| `GET` | `/health` | Public | Liveness probe |
| `GET` | `/health/detailed` | User / Admin key | Database + graph readiness probe |

---

## Database Schema

- `api_keys (id, key_hash, lookup_hash, name, tenant_id, role, created_at, last_used_at, revoked_at)`
- `agent_sessions (id, session_id, tenant_id, created_at, last_active_at, message_count)`
- `agent_messages (id, session_id, role, content, metadata, created_at)`

---

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | *(required if no OpenAI key)* | Groq API key for fast OpenAI-compatible chat inference |
| `GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | Groq OpenAI-compatible endpoint |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Default Groq chat model |
| `OPENAI_API_KEY` | *(optional)* | OpenAI key (fallback LLM or pgvector embeddings) |
| `POSTGRES_PASSWORD` | *(required)* | PostgreSQL password |
| `POSTGRES_HOST` / `PORT` / `DB` / `USER` | `localhost` / `5432` / `agentdb` / `agent` | Database connection settings |
| `LLM_MODEL` / `LLM_BASE_URL` | *(auto-resolved)* | Optional override for chat model and endpoint |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model for vector retrieval |
| `TAVILY_API_KEY` | `None` | Optional web search tool integration |
| `APP_ENV` / `LOG_LEVEL` / `LOG_FORMAT` | `development` / `INFO` / `json` | Runtime environment & structured logging |

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](./LICENSE) file for details.

Copyright (c) 2026 **Oussama Mejri (ENICarthage)**

---

## Author

**Oussama Mejri**  
Engineering Student at **ENICarthage** (*École Nationale d'Ingénieurs de Carthage*)  
- GitHub: [@oussama-mejri007](https://github.com/oussama-mejri007)  
- Email: [mejri3954@gmail.com](mailto:mejri3954@gmail.com)
