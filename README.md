<div align="center">

# 🧠 AI Growth OS

### *The Autonomous Operating System for Startup Growth*

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![SQLite](https://img.shields.io/badge/SQLite-local%20dev-003B57?logo=sqlite&logoColor=white)](https://sqlite.org)
[![Ollama](https://img.shields.io/badge/Ollama-qwen2.5%3A7b-purple)](https://ollama.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Feed it a business idea. It builds the strategy, finds leads, predicts revenue, detects bottlenecks, and deploys landing pages — autonomously.**

</div>

---

## 📌 What Is This?

AI Growth OS is a **full-stack agentic platform** that turns a raw business idea into an executable growth engine. It combines:

- 🤖 **Autonomous AI Agents** — market validation, lead generation, content strategy, revenue forecasting, bottleneck detection
- 💬 **Agentic Chat Interface** — talk to your business; agents execute tool calls in real-time
- 📊 **Predictive Analytics Engine** — scikit-learn Random Forest pipeline predicting conversion rates and revenue
- 🔍 **Bottleneck Detector** — automatically identifies acquisition, messaging, pricing, or product-market-fit failures
- 🚀 **Lifecycle Orchestrator** — autonomous loop that runs growth tasks without user intervention
- 🏗 **Workspace/Project Architecture** — persistent business contexts shared across all agents

---

## 🏗 System Architecture

```
ai-growth-os/
│
├── app/                                     ← FastAPI Async Backend
│   ├── main.py                              ← Lifespan startup, CORS, router mount
│   │
│   ├── api/
│   │   ├── auth.py                          ← JWT register/login
│   │   ├── workspaces.py                    ← Workspace CRUD
│   │   ├── projects.py                      ← Project CRUD + goal seeding
│   │   ├── chat.py                          ← Agentic chat endpoints
│   │   ├── analytics.py                     ← Predictive analytics endpoints
│   │   ├── leads.py                        ← Lead CRM (score, segment, convert)
│   │   ├── campaigns.py                     ← Email campaign orchestration
│   │   ├── lifecycle.py                     ← ICP, Landing Page, Forecast APIs
│   │   ├── goals.py                         ← Autonomous goal + task management
│   │   └── routes.py                        ← Market validation pipeline
│   │
│   ├── agents/
│   │   ├── growth_chat_agent.py             ← 🧠 Central orchestrator (LLM + tool dispatch)
│   │   ├── growth_orchestrator.py           ← 🔄 Autonomous daemon tick loop
│   │   ├── analytics_agent.py               ← 📊 Predictive analytics (RandomForest)
│   │   ├── probabilistic_analytics_agent.py ← 🎲 Bayesian lifecycle probability
│   │   ├── growth_auditor.py                ← 🔍 Bottleneck detector
│   │   ├── market_agent.py                  ← 🌍 Market validation pipeline
│   │   ├── lead_gen_agent.py                ← 🎯 ICP + lead channel generation
│   │   ├── communication_agent.py           ← ✉️  Multi-channel outreach writer
│   │   └── content_agent.py                 ← 📝 Content calendar generator
│   │
│   ├── core/
│   │   ├── tool_registry.py                 ← 🛠 Central tool registry (10+ tools)
│   │   ├── model_manager.py                 ← LLM abstraction (Ollama)
│   │   └── event_bus.py                     ← Async event pub/sub
│   │
│   ├── services/
│   │   ├── auth_service.py                  ← JWT, bcrypt
│   │   ├── embeddings.py                    ← SentenceTransformer vectorizer
│   │   ├── vector_store.py                  ← In-memory cosine similarity RAG
│   │   ├── retrieval.py                     ← Semantic chunk retrieval
│   │   ├── scraper.py                       ← Reddit + web scraping
│   │   ├── ml_analysis.py                   ← TF-IDF demand scoring
│   │   └── usage_service.py                 ← Plan quota enforcement
│   │
│   ├── models/
│   │   ├── db_models.py                     ← SQLAlchemy async ORM (15+ tables)
│   │   └── schemas.py                       ← Pydantic v2 request/response models
│   │
│   ├── database.py                          ← Async engine (SQLite dev / Postgres prod)
│   └── config.py                            ← Pydantic settings (.env)
│
└── frontend/                                ← Next.js 14 Premium UI
    └── src/
        ├── app/
        │   ├── workspaces/                  ← Animated workspace grid
        │   ├── projects/[id]/               ← Agentic chat + executive dashboard
        │   ├── login/ & register/           ← Auth pages (JWT)
        │   ├── growth/                      ← Intelligence dashboard
        │   └── agents/                      ← Agent-specific pages (leads, CRM)
        │
        ├── components/
        │   ├── AppSidebar.tsx               ← Collapsible workspace nav tree
        │   ├── GrowthIntelligenceDashboard.tsx ← Real-time metrics + charts
        │   └── MetricsCard.tsx              ← Animated KPI cards
        │
        └── lib/api.ts                       ← Typed Axios client (40+ endpoints)
```

---

## 🔬 Technical Deep Dive

### 1. 📊 Predictive Analytics Agent

**File:** `app/agents/analytics_agent.py`

A production-grade ML pipeline using **scikit-learn RandomForestClassifier** to predict lead conversion probabilities and 30-day revenue forecasts.

```python
# Synthetic-bootstrapped training (grows with real lead data)
# Feature vector: [lead_count, reply_rate, conversion_rate, avg_price, segment_entropy]

pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
])
pipeline.fit(X_train, y_train)

# Revenue forecast output
{
  "predicted_conversion_rate": 0.034,
  "forecasted_revenue_30d": 4250.0,
  "confidence": "Medium",
  "feature_importances": [
    {"feature": "reply_rate", "importance": 0.41},
    {"feature": "lead_count", "importance": 0.29}
  ]
}
```

**Endpoint:** `POST /api/v1/analytics/predict`

What it does:
- Trains on synthetic + real historical data
- Predicts conversion rate with confidence scoring
- Identifies which features drive revenue (feature importance)
- Projects 30-day and 90-day revenue scenarios
- Suggests optimization actions ranked by expected impact

---

### 2. 🔍 Bottleneck Detector (Growth Auditor)

**File:** `app/agents/growth_auditor.py`

An LLM-powered business health monitor that analyzes all project metrics and surfaces the **single most critical failure point** blocking growth.

```python
class GrowthAuditor:
    """
    Detects business bottlenecks across 4 failure categories:
    - ACQUISITION  → Traffic / lead generation problems
    - MESSAGING    → Email reply rates, open rates
    - PRICING      → Conversion drop-off at checkout
    - PM_FIT       → Retention / product-market fit signals
    """

    async def detect_bottleneck(self, project_id, db) -> BottleneckResult:
        metrics = await self._gather_metrics(project_id, db)

        # Rule-based detection first (fast path)
        bottleneck = self._rule_detect(metrics)

        # LLM deep analysis for nuanced cases
        if bottleneck.severity == "ambiguous":
            bottleneck = await self._llm_detect(metrics)

        return BottleneckResult(
            bottleneck_type=bottleneck.type,      # acquisition|messaging|pricing|pm_fit
            severity_level=bottleneck.severity,   # low|moderate|high|critical
            issue=bottleneck.description,
            recommended_next_action=bottleneck.fix,
            metrics_analyzed=metrics
        )
```

**Why this matters:** Most growth tools tell you *what* your metrics are. The Bottleneck Detector tells you *why* you're stuck and *what to do next*, automatically.

---

### 3. 🎲 Probabilistic Lifecycle Engine

**File:** `app/agents/probabilistic_analytics_agent.py`

A **Bayesian probability model** that estimates the likelihood your startup reaches its revenue goal, and flags existential risks before they materialize.

```python
# Multi-signal probability scoring
signals = {
    "demand_validated": demand_score > 60,
    "icp_defined":      len(icps) > 0,
    "landing_live":     landing_page is not None,
    "leads_captured":   lead_count > 10,
    "revenue_flowing":  mrr > 0,
}

goal_probability = weighted_bayes(signals, priors=historical_startup_data)
# → 0.73 (73% probability of hitting $5,000 MRR target)

risk_level = classify_risk(goal_probability)
# → "moderate" | "high" | "critical"
```

---

### 4. 🧠 Growth Chat Agent (LLM Orchestrator)

**File:** `app/agents/growth_chat_agent.py`

The central brain. Every user message enters here. The LLM decides which tool to call, calls it, then chains up to 3 tool calls per turn to deliver a complete answer.

```python
# Agentic loop — up to 3 chained tool calls per message
for iteration in range(MAX_TOOL_CALLS):
    llm_response = ModelManager.call_primary(
        system=system_prompt,   # Includes full project context
        messages=history        # Rolling 20-message window + summary
    )

    if llm_response.get("action") == "tool_call":
        tool_name = llm_response["tool"]
        result = await TOOL_REGISTRY.call(tool_name, params, project_id, db)
        # Inject tool result back into message history
        history.append({"role": "tool", "content": result})
    else:
        break  # Final response ready

# Tool Registry (10+ tools available to the LLM)
TOOLS = [
    "analyze_market",          # TF-IDF demand scoring + Reddit validation
    "generate_icp",            # Ideal customer profile generation
    "create_landing_page",     # Full landing page schema (7 sections)
    "run_revenue_forecast",    # 30/90-day revenue projection
    "detect_bottlenecks",      # Growth audit + critical issue
    "generate_outreach",       # Multi-channel email sequence
    "list_leads",              # CRM query
    "score_leads",             # ML lead scoring
    "generate_content_plan",   # SEO + social calendar
    "get_competitor_analysis", # Competitor feature extraction
]
```

---

### 5. 🔄 Autonomous Orchestrator (Growth Loop)

**File:** `app/agents/growth_orchestrator.py`

A background daemon that ticks every N minutes, autonomously progressing through the growth lifecycle without user interaction.

```
Tick Loop:
  ┌─────────────────────────────────────────────────┐
  │  1. Check GrowthGoal status                      │
  │  2. Identify next incomplete lifecycle stage     │
  │  3. Dispatch appropriate agent                   │
  │  4. Store results + emit event                   │
  │  5. Sleep → repeat                               │
  └─────────────────────────────────────────────────┘

Lifecycle Stages (auto-progressed):
  VALIDATE_MARKET → DEFINE_ICP → BUILD_LANDING_PAGE →
  RUN_FORECAST → GENERATE_LEADS → LAUNCH_OUTREACH →
  DETECT_BOTTLENECK → OPTIMIZE
```

---

### 6. 🌍 Full Market Validation Pipeline

**File:** `app/agents/market_agent.py`

10-step signal processing pipeline from raw idea → strategy report:

```
POST /api/v1/validate-idea
         │
         ├── 1. job_manager          → UUID job tracking
         ├── 2. reddit_scraper       → Real market signals (BeautifulSoup4)
         ├── 3. competitor_scraper   → Homepage reverse-engineering
         ├── 4. feature_extractor    → Pricing / features / positioning
         ├── 5. chunker              → 500-800 word semantic chunks
         ├── 6. embeddings           → SentenceTransformer (all-MiniLM-L6-v2)
         ├── 7. vector_store         → Cosine similarity RAG index
         ├── 8. ml_analysis          → TF-IDF CountVectorizer demand score (0-100)
         ├── 9. retrieval            → Top-5 semantically relevant chunks
         └── 10. llm_service         → Ollama qwen2.5:7b full strategy report
                  │
                  ▼
        IdeaValidationResponse {
          demand_score,
          top_keywords,
          competitor_analysis[],
          revenue_potential { tam, mrr_potential, confidence },
          saturation_index,     ← "Blue Ocean" | "Moderate" | "Saturated"
          seven_day_plan[],
          strategy_report
        }
```

---

## ⚙️ Tech Stack

| Layer | Technology | Why |
|---|---|---|
| **Backend** | FastAPI (async) | High-performance async I/O for concurrent agent calls |
| **Database** | SQLAlchemy async + SQLite/PostgreSQL | Dev-zero-config, prod-ready swap |
| **LLM** | Ollama (qwen2.5:7b) | Private, local, no API costs |
| **Embeddings** | SentenceTransformers (all-MiniLM-L6-v2) | Fast semantic search |
| **ML** | scikit-learn RandomForest, TF-IDF | Interpretable, no GPU required |
| **Frontend** | Next.js 14 + Framer Motion | SSR + premium animations |
| **Styling** | TailwindCSS + custom design system | Glassmorphism UI |
| **Auth** | JWT (python-jose) + bcrypt (passlib) | Stateless, secure |
| **Scraping** | Requests + BeautifulSoup4 | Light-weight market signal collection |

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10+ | `python --version` |
| Node.js | 18+ | `node --version` |
| Ollama | latest | [ollama.com](https://ollama.com) |
| Git | any | — |

### 1. Clone

```bash
git clone https://github.com/YOUR_USERNAME/ai-growth-os.git
cd ai-growth-os
```

### 2. Pull the LLM

```bash
ollama pull qwen2.5:7b
ollama serve   # keep this running
```

### 3. Backend

```bash
# Create virtual environment
python -m venv .venv

# Activate
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

# Install deps
pip install -r requirements.txt

# Configure environment
copy .env.example .env          # Windows
# cp .env.example .env          # macOS/Linux
# Edit JWT_SECRET at minimum

# Launch backend (auto-creates SQLite DB on first run)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:3000
```

### 5. Register & Start

```bash
# Register via API
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "you@example.com", "password": "yourpassword123"}'

# Or just open http://localhost:3000/register in your browser
```

---

## 🔗 API Reference

### Authentication
```
POST /api/v1/auth/register    → JWT token + user
POST /api/v1/auth/login       → JWT token + user
```

### Workspaces & Projects
```
GET/POST   /api/v1/workspaces
GET        /api/v1/workspaces/{id}
GET/POST   /api/v1/workspaces/{ws_id}/projects
GET/PATCH  /api/v1/projects/{id}
GET        /api/v1/projects/{id}/events
GET        /api/v1/projects/{id}/tasks
```

### Agentic Chat
```
POST /api/v1/projects/{id}/chat              → Send message to Growth Agent
GET  /api/v1/projects/{id}/chat/sessions     → List sessions
GET  /api/v1/chat/sessions/{id}/messages     → Message history
PUT  /api/v1/chat/messages/{id}              → Edit message
DEL  /api/v1/chat/messages/{id}              → Delete message
```

### Predictive Analytics
```
POST /api/v1/analytics/predict    → RandomForest conversion + revenue forecast
```

### Bottleneck Detection
```
POST /api/v1/lifecycle/{id}/bottlenecks   → Detect critical growth blocker
```

### Lifecycle Engine
```
POST /api/v1/lifecycle/{id}/icp           → Generate Ideal Customer Profile
GET  /api/v1/lifecycle/{id}/icp
POST /api/v1/lifecycle/{id}/landing-page  → Generate 7-section landing schema
GET  /api/v1/lifecycle/{id}/landing-page
POST /api/v1/lifecycle/{id}/forecast      → 30/90-day revenue projection
GET  /api/v1/lifecycle/{id}/forecast
POST /api/v1/lifecycle/{id}/outreach      → Multi-step email sequence
```

### Market Validation
```
POST /api/v1/validate-idea         → Full 10-step market validation pipeline
GET  /api/v1/reports               → Validation history
```

### Lead CRM
```
GET/POST  /api/v1/leads/
GET/PUT   /api/v1/leads/{id}
POST      /api/v1/leads/{id}/score
GET       /api/v1/leads/analytics
```

📖 **Interactive Swagger Docs:** `http://localhost:8000/docs`

---

## ⚙️ Environment Configuration

Create `.env` from `.env.example`:

```env
# Database (SQLite default — zero config for local dev)
DATABASE_URL=sqlite+aiosqlite:///./growth_os.db
# Production: postgresql+asyncpg://user:pass@host/dbname

# Security
JWT_SECRET=your-very-long-random-secret-here
JWT_EXPIRE_MINUTES=1440

# AI / LLM
OLLAMA_MODEL=qwen2.5:7b
OLLAMA_BASE_URL=http://localhost:11434
EMBEDDING_MODEL=all-MiniLM-L6-v2

# RAG
RETRIEVAL_TOP_K=5

# Optional: Stripe billing
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

---

## 🗺 Roadmap

- [x] Workspace + Project architecture
- [x] Agentic chat with tool dispatch
- [x] RandomForest predictive analytics
- [x] Bottleneck detector (4-category)
- [x] Probabilistic lifecycle scoring
- [x] Autonomous orchestrator daemon
- [x] Lead CRM with ML scoring
- [x] Email campaign sequencing
- [x] Landing page schema generator
- [ ] Async job queue (Celery/Redis)
- [ ] Multi-LLM support (Gemma 3, Llama 3)
- [ ] WhatsApp / Telegram outreach integration
- [ ] PDF strategy report export
- [ ] LangGraph agent graph visualization
- [ ] Team collaboration (multi-user workspaces)

---

## 📄 License

MIT — build freely, grow boldly.

---

<div align="center">
Built with 🧠 by Zahid Ahmed — <em>autonomous growth, zero friction</em>
</div>
