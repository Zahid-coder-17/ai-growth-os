# 🧠 Migration Notes: AI Growth OS v0.5

## Overview
This update transforms the "AI Growth OS" from a collection of fragmented, route-based agent tools into a unified **Workspace → Project → Agentic Chat** architecture. 

Users no longer manually call specific agents from the navbar. Instead, they create **Projects** that hold persistent business context, and interact with a central **AI Growth Advisor** via chat.

## 🏗 Key Structural Changes

### 1. New Database Models
- **`Workspace`**: A container for related projects (e.g., Client A, Client B).
- **`Project`**: The "Single Source of Truth." Stores the business idea, audience, and pricing. Agents read this context automatically.
- **`ChatSession` & `ChatMessage`**: Persistent conversation history. Messages log tool calls for full transparency.

### 2. The Tool Registry (`app/core/tool_registry.py`)
- Agents are now **Tools** that the LLM can decide to call based on the user's message.
- Supported tools: `validate_market`, `generate_icp`, `generate_outreach`, `generate_content_plan`, `forecast_revenue`, `detect_bottleneck`, `score_leads`.

### 3. Agentic Chat (`app/agents/growth_chat_agent.py`)
- Injects project context into every prompt.
- Handlers for tool-calling: `LLM Call 1` (Detect Action) → `Execute Tool` → `LLM Call 2` (Synthesize Result).

## 🚀 Migration Steps

### 1. Database Update
Run the application to trigger automatic table creation:
```bash
python -m app.main
```
New tables created: `workspaces`, `projects`, `chat_sessions`, `chat_messages`.

### 2. UI Entry Point
- The main navigation now centers around the **Workspaces** link.
- Users should be encouraged to migrate their manual business idea entries into **Projects** to benefit from the persistent context.

### 3. Usage & Billing
- Every tool call made via chat is logged in the `agent_runs` table.
- Plan limits (Free: 5 runs, Pro: 50 runs) are enforced globally across both the old routes and the new chat interface.

## 🎨 Design System
- New components use **Framer Motion** for fluid animations.
- Icons from **Lucide React**.
- Typography: **Inter** (Google Fonts).

---
*Developed by the AI Growth OS Engineering Team.*
