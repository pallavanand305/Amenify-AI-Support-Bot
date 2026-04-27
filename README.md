# Amenify AI Support Bot

A production-ready AI-powered customer support API built with Python, Django, and Django REST Framework. The bot answers resident questions using a curated FAQ knowledge base backed by OpenAI's chat completion API.

---

## Candidate Information

| Field | Value |
|---|---|
| **Name**  | Pallav Anand |
| **Email** | `pallavanand305@gmail.com` |
| **LinkedIn** | `https://www.linkedin.com/in/pallav-anand-8a32a625a/` |

---

## Live Demo

| | URL |
|---|---|
| **Chat UI** | https://amenify-ai-support-bot.onrender.com/ |
| **API endpoint** | https://amenify-ai-support-bot.onrender.com/support/chat |
| **Health check** | https://amenify-ai-support-bot.onrender.com/health |

> Hosted on Render (free tier). The first request after a period of inactivity may take ~30 s to cold-start — this is expected behaviour on the free plan.

---

## Tech Stack

| Layer | Choice |
|---|---|
| Language | Python 3.12 |
| Framework | Django 4.2 + Django REST Framework 3.15 |
| AI | OpenAI `gpt-4o-mini` (chat completions) |
| Server | Gunicorn (gthread workers) |
| Static files | WhiteNoise |
| Logging | structlog (JSON) |
| Error tracking | Sentry SDK (optional) |
| Containerisation | Docker (multi-stage) |

---

## Project Structure

```
amenify-ai-support-bot/
├── config/
│   ├── settings.py       # All Django settings
│   ├── urls.py           # Root URL conf
│   └── wsgi.py
├── support/
│   ├── faq.py            # FAQ knowledge base
│   ├── ai_client.py      # OpenAI wrapper + system prompt
│   ├── serializers.py    # Request / response validation
│   ├── views.py          # SupportChatView + UIView
│   ├── urls.py           # App URL patterns
│   ├── exceptions.py     # Consistent error shapes
│   └── tests/
│       └── test_chat_endpoint.py
├── templates/
│   └── index.html        # Minimal chat UI
├── Dockerfile
├── Procfile              # Heroku / Railway / Render
├── requirements.txt
├── .env.example
└── manage.py
```

---

## API Reference

### `POST /support/chat`

**Request**

```json
{
  "message": "How do I cancel a booking?"
}
```

| Field | Type | Constraints |
|---|---|---|
| `message` | string | 1–1000 characters, required |

**Response 200**

```json
{
  "reply": "Go to 'My Bookings' in the app, select the booking you want to change...",
  "source": "faq_ai"
}
```

| Field | Values |
|---|---|
| `reply` | The assistant's answer |
| `source` | `faq_ai` — answered from FAQ; `fallback` — question not covered |

**Response 400**

```json
{
  "errors": {
    "message": ["Message cannot be blank."]
  }
}
```

---

## Running Locally

### 1. Clone and set up environment

```bash
git clone https://github.com/pallavanand305/Amenify-AI-Support-Bot.git
cd amenify-ai-support-bot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Edit .env — set OPENAI_API_KEY at minimum
```

### 3. Run migrations and start the server

```bash
python manage.py migrate
python manage.py runserver
```

Open `http://localhost:8000` for the chat UI, or hit the API directly:

```bash
curl -X POST http://localhost:8000/support/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What services does Amenify offer?"}'
```

### 4. Run tests

```bash
python manage.py test support.tests
```

---

## Docker

```bash
docker build -t amenify-support-bot .
docker run -p 8000:8000 --env-file .env amenify-support-bot
```

---

## Additional Endpoints

### `GET /health`

Returns `{"status": "ok"}` with HTTP 200. Used by load balancers and container health checks. Not throttled.

### `GET /`

Serves the minimal chat UI.

---

## Deployment (AWS / GCP / Render / Railway)

The app is 12-factor compliant — all configuration is via environment variables.

**Render (recommended for quick demo)**

1. Connect your GitHub repo.
2. Set environment variables from `.env.example`.
3. Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
4. Start command: `gunicorn config.wsgi --workers 2 --threads 4 --worker-class gthread`

**AWS ECS / GCP Cloud Run**

Build and push the Docker image, then deploy the container with env vars injected via AWS Secrets Manager or GCP Secret Manager.

---

## Pre-Share Deployment Checklist

Before sharing the URL, verify each item below:

- [ ] `OPENAI_API_KEY` set in Render environment variables (not committed to git)
- [ ] `DJANGO_SECRET_KEY` set to a long random string in Render env vars
- [ ] `DEBUG=False` in production env vars
- [ ] `ALLOWED_HOSTS` includes the Render domain (e.g. `amenify-ai-support-bot.onrender.com`)
- [ ] `CORS_ALLOWED_ORIGINS` updated if a separate frontend domain is used
- [ ] `GET /health` returns `{"status": "ok"}` — confirms the container is live
- [ ] `POST /support/chat` with `{"message": "What is Amenify?"}` returns a valid reply
- [ ] `.env` is listed in `.gitignore` and not pushed to GitHub
- [ ] No secrets in git history (`git log --all -- .env` should return nothing)

---

# Part 2: System Design & Engineering

---

## 1. Scale

**Horizontal scaling** is the primary lever. The API is stateless — no session state is stored in the process — so any number of instances can run behind a load balancer without coordination.

**Compute layer**

- Run behind an Application Load Balancer (AWS ALB / GCP HTTPS LB).
- Auto-scale ECS tasks or Cloud Run instances based on CPU and request-per-second metrics.
- Gunicorn with `gthread` workers handles I/O-bound OpenAI calls efficiently without blocking the event loop.

**Caching**

- Cache FAQ-based responses in Redis (keyed on a normalised hash of the user message). A large fraction of support questions are repetitive — "How do I cancel?" will be asked thousands of times. A cache hit avoids an OpenAI round-trip entirely, cutting both latency and cost.
- TTL: 24 hours for FAQ answers (content rarely changes).

**Rate limiting**

- DRF throttling (30 req/min per IP) at the application layer.
- AWS WAF / Cloud Armor at the edge for volumetric abuse.

**Database**

- The current design is stateless and needs no DB for the chat path. If conversation history or analytics are added, use PostgreSQL with read replicas for query offload.

---

## 2. Latency

**Targets:** p50 < 800 ms, p99 < 2 s (dominated by OpenAI round-trip).

| Technique | Impact |
|---|---|
| Redis response cache | Eliminates OpenAI call for repeated questions (~50–70% of traffic) |
| `gpt-4o-mini` model | 3–5× faster than `gpt-4o` with acceptable quality for FAQ tasks |
| Streaming responses | Stream tokens to the client so perceived latency drops even if total time is the same |
| CDN for static assets | Edge-cached HTML/CSS/JS; zero origin hits |
| Connection pooling | `conn_max_age=600` keeps DB connections warm |
| Async workers | Move to `uvicorn` + `async` views if sub-100 ms non-AI paths are needed |

---

## 3. Reliability

**Graceful degradation** is the core principle. If OpenAI is unavailable, the bot returns a safe, human-readable fallback message rather than a 500 error. Users are never left with a broken experience.

**Circuit breaker** — wrap the OpenAI client with a circuit breaker (e.g., `pybreaker`). After N consecutive failures, open the circuit and serve the fallback immediately without waiting for the timeout.

**Retries with exponential backoff** — retry transient 429 / 5xx errors from OpenAI up to 3 times with jitter.

**Health checks** — expose `GET /health` returning `{"status": "ok"}`. The load balancer uses this to drain unhealthy instances before they receive traffic.

**Multi-AZ deployment** — run at least two instances in separate availability zones so a single AZ failure does not cause downtime.

**SLO targets:** 99.9% availability, < 1% error rate on the `/support/chat` path.

---

## 4. Deployments

**CI/CD pipeline (GitHub Actions)**

```
push to main
  → lint (ruff) + type check (mypy)
  → unit tests (pytest)
  → build Docker image
  → push to ECR / Artifact Registry
  → deploy to staging (auto)
  → smoke test staging
  → deploy to production (manual approval gate)
```

**Zero-downtime deploys**

- Rolling updates: new tasks start before old ones are drained.
- Health check grace period ensures the new container is ready before traffic is shifted.

**Feature flags** — use a lightweight flag system (LaunchDarkly or a simple DB table) to roll out new AI models or prompt changes to a percentage of traffic before full rollout.

**Rollback** — every deploy tags the Docker image with the Git SHA. Rolling back is a one-command re-deploy of the previous image tag.

**Environment promotion** — `dev → staging → production`. Staging mirrors production configuration; no config changes go directly to production.

---

## 5. Hallucination Prevention

This is the most critical constraint for a support bot. The approach is layered:

**1. Closed-domain system prompt**

The system prompt explicitly instructs the model to answer *only* from the provided FAQ and to return a fixed fallback string for anything outside it. The FAQ is injected verbatim into the prompt — the model has no need to recall facts from training data.

**2. Temperature = 0**

Deterministic sampling eliminates creative variation. The model picks the highest-probability token at every step, which keeps answers close to the source material.

**3. Fallback detection**

The `source` field in the response distinguishes `faq_ai` (answered from FAQ) from `fallback` (question not covered). This can be used to flag responses for human review or to route the user to a live agent.

**4. Retrieval-Augmented Generation (RAG) — next step**

For a larger knowledge base, replace the full-FAQ-in-prompt approach with a vector search (pgvector / Pinecone). Embed the user query, retrieve the top-K most relevant FAQ chunks, and inject only those into the prompt. This keeps the context window focused and further reduces the surface area for hallucination.

**5. Output validation**

Post-process the model's reply to check for known hallucination signals (e.g., invented phone numbers, URLs not in the FAQ). Flag or suppress suspicious responses.

---

## 6. CAP Tradeoffs

The chat endpoint is **AP** (Available + Partition-tolerant) by design.

- **Availability over consistency:** A support bot must respond even if a downstream service (OpenAI, a cache node) is temporarily unreachable. The fallback message ensures the user always gets a response.
- **Eventual consistency is acceptable:** FAQ content changes infrequently. A stale cached answer for a few minutes is far less harmful than a 503 error.
- **Where consistency matters:** If conversation history or billing data is introduced, those writes go to a strongly-consistent primary DB (PostgreSQL with synchronous replication). Reads can tolerate slight lag from a replica.

In practice, the system avoids needing strong consistency on the hot path by keeping the chat endpoint stateless.

---

## 7. Data Modeling

**Current state (stateless):** No persistent data is written per request. The FAQ lives in code.

**Planned schema for analytics and history:**

```sql
-- Tracks every support interaction for analytics and quality review
CREATE TABLE support_conversations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id  UUID NOT NULL,           -- client-generated, groups turns
    user_message TEXT NOT NULL,
    bot_reply    TEXT NOT NULL,
    source       VARCHAR(20) NOT NULL,   -- 'faq_ai' | 'fallback'
    model        VARCHAR(50) NOT NULL,
    latency_ms   INTEGER,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_conversations_session ON support_conversations(session_id);
CREATE INDEX idx_conversations_created ON support_conversations(created_at DESC);

-- FAQ entries managed via admin (enables non-engineer updates)
CREATE TABLE faq_entries (
    id         SERIAL PRIMARY KEY,
    question   TEXT NOT NULL,
    answer     TEXT NOT NULL,
    keywords   TEXT[],
    is_active  BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

**Design notes:**
- `session_id` is client-generated (UUID v4) so multi-turn conversations can be grouped without server-side session state.
- `source` enables filtering fallback responses for human review.
- FAQ entries in the DB allow non-engineers to update content without a code deploy.
- No PII is stored in `user_message` by default; a data-retention policy should truncate or anonymise rows older than 90 days.

---

## 8. Observability

**Three pillars:**

**Metrics (Prometheus / CloudWatch)**
- `support_chat_requests_total` — labelled by `source` and `status_code`
- `support_chat_latency_seconds` — histogram, p50/p95/p99
- `openai_api_errors_total` — labelled by error type
- `cache_hit_ratio` — Redis cache effectiveness

**Logs (structlog → JSON → CloudWatch Logs / Datadog)**

Every request emits a structured JSON log line:
```json
{
  "event": "chat_response_sent",
  "source": "faq_ai",
  "latency_ms": 420,
  "model": "gpt-4o-mini",
  "prompt_tokens": 1240,
  "completion_tokens": 87,
  "timestamp": "2026-04-27T10:00:00Z"
}
```

**Traces (OpenTelemetry → Jaeger / AWS X-Ray)**
- Instrument the view, AI client, and cache layer.
- Trace IDs propagate through all log lines for correlation.
- Identify slow spans (e.g., OpenAI taking 3 s on a specific request).

**Alerting**
- PagerDuty alert if error rate > 2% over 5 minutes.
- Alert if OpenAI p99 latency > 5 s (likely rate-limited or degraded).
- Alert if fallback rate spikes > 30% (may indicate prompt regression).

---

## 9. Debugging

**Local debugging**

- Set `DEBUG=True` in `.env` to get Django's detailed error pages.
- structlog outputs human-readable logs in development.
- `python manage.py test support.tests -v 2` for verbose test output.

**Production debugging workflow**

1. **Reproduce with logs** — filter CloudWatch / Datadog by `trace_id` or `session_id` to reconstruct the exact sequence of events for a failing request.
2. **Inspect the prompt** — log the full system prompt + user message (redacted of PII) at `DEBUG` level behind a feature flag. Enable temporarily to inspect what the model received.
3. **Replay the request** — use the logged `user_message` to replay the exact call against the OpenAI API in a staging environment.
4. **Sentry** — unhandled exceptions are captured with full stack traces, request context, and breadcrumbs. Each Sentry event links back to the Git SHA that was deployed.
5. **OpenAI rate limits** — monitor `x-ratelimit-remaining-requests` response headers. Log a warning when below 20% of the limit.
6. **Canary analysis** — when deploying a new prompt or model, compare fallback rate, latency, and user satisfaction scores between the canary and baseline cohorts before full rollout.

---

*Built for the Amenify engineering take-home assessment.*
