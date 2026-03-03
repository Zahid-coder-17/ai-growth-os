"""
db_models.py
------------
SQLAlchemy ORM models — compatible with both SQLite (dev) and PostgreSQL (prod).

UUID primary keys are stored as VARCHAR(36) strings for cross-DB compatibility.
JSON columns use SQLAlchemy's JSON type, which maps to TEXT on SQLite.

v0.4.0 — Added: Lead, EmailTemplate, EmailLog, Campaign, MarketSnapshot
"""

import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _new_uuid() -> str:
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    plan: Mapped[str] = mapped_column(String(20), default="free", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    reports: Mapped[list["IdeaReport"]] = relationship(
        "IdeaReport", back_populates="user", cascade="all, delete-orphan"
    )
    leads: Mapped[list["Lead"]] = relationship(
        "Lead", back_populates="user", cascade="all, delete-orphan"
    )
    market_snapshots: Mapped[list["MarketSnapshot"]] = relationship(
        "MarketSnapshot", back_populates="user", cascade="all, delete-orphan"
    )
    workspaces: Mapped[list["Workspace"]] = relationship(
        "Workspace", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User id={self.id!r} email={self.email!r}>"


# ---------------------------------------------------------------------------
# IdeaReport
# ---------------------------------------------------------------------------

class IdeaReport(Base):
    __tablename__ = "idea_reports"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    idea: Mapped[str] = mapped_column(Text, nullable=False)
    target_market: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    project_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Scalar metric for quick list display
    demand_score: Mapped[Optional[float]] = mapped_column(nullable=True)

    # Full structured data — stored as JSON
    metrics: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    retrieved_insights: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    competitor_analysis: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    strategy_report: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # v0.4 additions
    revenue_estimate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    saturation_index: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    confidence_score: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    seven_day_plan: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="reports")

    def __repr__(self) -> str:
        return f"<IdeaReport id={self.id!r} idea={self.idea[:40]!r}>"


# ---------------------------------------------------------------------------
# AgentRun
# ---------------------------------------------------------------------------

class AgentRun(Base):
    """One row per AI agent execution (lead gen / communication / content)."""

    __tablename__ = "agent_runs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    agent_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # "leads" | "communicate" | "content" | "analytics"
    input_summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    project: Mapped[Optional["Project"]] = relationship("Project")

    def __repr__(self) -> str:
        return f"<AgentRun id={self.id!r} agent={self.agent_type!r} user={self.user_id!r} project={self.project_id!r}>"


# ---------------------------------------------------------------------------
# Lead  (v0.4 — CRM Engine)
# ---------------------------------------------------------------------------

class Lead(Base):
    """Stores real leads with scoring, segmentation, and conversion tracking."""

    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    company: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    segment: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # e.g. "cold_email" | "linkedin" | "referral"

    # Scoring (0–100)
    interest_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    llm_intent_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    engagement_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    recency_score: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)

    # Interaction metadata
    emails_sent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    replies_received: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_contacted: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    # Status: NEW | CONTACTED | REPLIED | CONVERTED | LOST
    status: Mapped[str] = mapped_column(
        String(20), default="NEW", nullable=False, index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="leads")
    project_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="leads")
    email_logs: Mapped[list["EmailLog"]] = relationship(
        "EmailLog", back_populates="lead", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Lead id={self.id!r} email={self.email!r} status={self.status!r}>"


# ---------------------------------------------------------------------------
# EmailTemplate  (v0.4 — Template Performance Engine)
# ---------------------------------------------------------------------------

class EmailTemplate(Base):
    """Email templates with tracked performance metrics for optimization."""

    __tablename__ = "email_templates"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    channel: Mapped[str] = mapped_column(String(50), nullable=False)  # email | linkedin | twitter
    tone: Mapped[str] = mapped_column(String(50), nullable=False)
    subject: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Performance tracking
    send_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reply_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conversion_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Derived metrics (updated on each send)
    reply_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    conversion_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    template_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    email_logs: Mapped[list["EmailLog"]] = relationship(
        "EmailLog", back_populates="template", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<EmailTemplate id={self.id!r} name={self.name!r} score={self.template_score:.2f}>"


# ---------------------------------------------------------------------------
# EmailLog  (v0.4 — Email Performance Tracking)
# ---------------------------------------------------------------------------

class EmailLog(Base):
    """Tracks every email sent, plus reply and conversion outcomes."""

    __tablename__ = "email_logs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    lead_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True
    )
    template_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("email_templates.id", ondelete="SET NULL"), nullable=True
    )
    campaign_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True
    )

    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    reply_received: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    converted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reply_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True) # e.g. "positive", "negative", "neutral"
    conversion_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    step_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Objection handling
    objection_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    objection_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    lead: Mapped["Lead"] = relationship("Lead", back_populates="email_logs")
    template: Mapped[Optional["EmailTemplate"]] = relationship("EmailTemplate", back_populates="email_logs")

    def __repr__(self) -> str:
        return f"<EmailLog id={self.id!r} lead={self.lead_id!r} reply={self.reply_received}>"


# ---------------------------------------------------------------------------
# Campaign  (v0.4 — Multi-Step Campaign Logic)
# ---------------------------------------------------------------------------

class Campaign(Base):
    """Multi-step email campaign with scheduling and completion tracking."""

    __tablename__ = "campaigns"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    idea: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="active", nullable=False
    )  # active | paused | completed

    # Steps: list of {step, days_offset, subject, body, cta}
    steps: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    project_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    segment_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("icps.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # Outreach logic
    daily_limit: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    send_window: Mapped[Optional[str]] = mapped_column(String(50), nullable=True) # e.g. "9-5 EST"

    # Tracking
    total_leads: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completed_leads: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    send_limit_per_day: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    sends_today: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="campaigns")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Campaign id={self.id!r} name={self.name!r} status={self.status!r}>"


# ---------------------------------------------------------------------------
# EmailAccount (Outreach Execution)
# ---------------------------------------------------------------------------

class EmailAccount(Base):
    """SMTP configuration for automated outreach."""
    __tablename__ = "email_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    smtp_host: Mapped[str] = mapped_column(String(255), nullable=False)
    smtp_port: Mapped[int] = mapped_column(Integer, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    encrypted_password: Mapped[str] = mapped_column(String(255), nullable=False)
    
    daily_limit: Mapped[int] = mapped_column(Integer, default=50)
    provider: Mapped[str] = mapped_column(String(50), default="smtp") # smtp | gmail | outlook
    active_status: Mapped[bool] = mapped_column(Boolean, default=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<EmailAccount email={self.email!r}>"


# ---------------------------------------------------------------------------
# MarketSnapshot  (v0.4 — Historical Trend Tracking)
# ---------------------------------------------------------------------------

class MarketSnapshot(Base):
    """Stores point-in-time market intelligence snapshots for trend analysis."""

    __tablename__ = "market_snapshots"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    idea_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    idea_text: Mapped[str] = mapped_column(Text, nullable=False)

    demand_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    revenue_estimate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    saturation_index: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    confidence_score: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # TAM and monthly revenue potential
    tam_estimate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_revenue_potential: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    competitor_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    top_keywords: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="market_snapshots")

    def __repr__(self) -> str:
        return f"<MarketSnapshot id={self.id!r} idea={self.idea_text[:40]!r}>"


# ---------------------------------------------------------------------------
# GrowthGoal  (Hybrid Agentic System)
# ---------------------------------------------------------------------------

class GrowthGoal(Base):
    """
    Top-level goal that drives the autonomous agent loop.
    The orchestrator reads this to decide what to do next.

    Lifecycle: active → paused (user override) → completed
    """

    __tablename__ = "growth_goals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    idea: Mapped[str] = mapped_column(Text, nullable=False)
    target_revenue: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), default="active", nullable=False, index=True
    )  # active | paused | completed

    # Outputs populated as the loop progresses
    demand_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    revenue_forecast: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Safety: track daily cycle count to prevent runaway agent loops
    cycles_today: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_cycle_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="growth_goal")
    agent_states: Mapped[list["AgentState"]] = relationship(
        "AgentState", back_populates="goal", cascade="all, delete-orphan"
    )
    event_logs: Mapped[list["AgentEventLog"]] = relationship(
        "AgentEventLog", back_populates="goal", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["GrowthTask"]] = relationship(
        "GrowthTask", back_populates="goal", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<GrowthGoal id={self.id!r} status={self.status!r} idea={self.idea[:40]!r}>"


# ---------------------------------------------------------------------------
# AgentState  (Persistent Memory per Agent per Goal)
# ---------------------------------------------------------------------------

class AgentState(Base):
    """
    Each agent's persistent memory for a given goal.
    Agents MUST read this before acting — no stateless decisions.

    state_json contains:
      last_decision, performance_metrics, thresholds, last_run timestamp
    """

    __tablename__ = "agent_states"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    goal_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("growth_goals.id", ondelete="CASCADE"), nullable=False, index=True
    )
    agent_name: Mapped[str] = mapped_column(String(50), nullable=False)
    state_json: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    goal: Mapped["GrowthGoal"] = relationship("GrowthGoal", back_populates="agent_states")

    def __repr__(self) -> str:
        return f"<AgentState agent={self.agent_name!r} goal={self.goal_id!r}>"


# ---------------------------------------------------------------------------
# AgentEventLog  (Full Audit Trail)
# ---------------------------------------------------------------------------

class AgentEventLog(Base):
    """
    Immutable append-only log of every decision made by every agent.
    Powers the Activity Timeline in the frontend.

    event_type examples:
      GOAL_STARTED, VALIDATION_DONE, HIGH_DEMAND_DETECTED, LOW_DEMAND_DETECTED,
      ICP_GENERATED, HOT_LEAD_DETECTED, OUTREACH_DRAFTED, FORECAST_COMPUTED,
      BOTTLENECK_DETECTED, REFINEMENT_SUGGESTED, TASK_COMPLETED, TASK_FAILED
    """

    __tablename__ = "agent_event_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    goal_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("growth_goals.id", ondelete="CASCADE"), nullable=True, index=True
    )
    project_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    agent_name: Mapped[str] = mapped_column(String(50), nullable=False)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    payload: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    goal: Mapped[Optional["GrowthGoal"]] = relationship("GrowthGoal", back_populates="event_logs")

    def __repr__(self) -> str:
        return f"<AgentEventLog event={self.event_type!r} agent={self.agent_name!r}>"


# ---------------------------------------------------------------------------
# GrowthTask  (Task Queue for Orchestrator)
# ---------------------------------------------------------------------------

class GrowthTask(Base):
    """
    Pending work items created by the orchestrator and executed on each tick.
    One task executed per tick — no runaway parallelism.

    status:
      pending        → waiting to be executed
      running        → currently executing
      done           → completed successfully
      failed         → execution error (result contains error details)
      awaiting_review → outreach tasks waiting for user approval (AUTO_SEND=False)

    task_type examples:
      validate_idea, generate_leads, run_forecast,
      generate_outreach, suggest_refinement, detect_bottleneck
    """

    __tablename__ = "growth_tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    goal_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("growth_goals.id", ondelete="CASCADE"), nullable=True, index=True
    )
    project_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    task_type: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), default="pending", nullable=False, index=True
    )
    priority: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    payload: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    result: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    goal: Mapped["GrowthGoal"] = relationship("GrowthGoal", back_populates="tasks")

    def __repr__(self) -> str:
        return f"<GrowthTask type={self.task_type!r} status={self.status!r} priority={self.priority}>"


# ---------------------------------------------------------------------------
# Workspace  (Workspace → Project → Chat Architecture)
# ---------------------------------------------------------------------------


class Workspace(Base):
    """
    Top-level organisational unit. One user → many workspaces.
    A workspace groups related projects (e.g. one workspace per business/client).
    """

    __tablename__ = "workspaces"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    emoji: Mapped[str] = mapped_column(String(10), default="🚀", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    user: Mapped["User"] = relationship("User", back_populates="workspaces")
    projects: Mapped[list["Project"]] = relationship(
        "Project", back_populates="workspace", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Workspace id={self.id!r} name={self.name!r}>"


# ---------------------------------------------------------------------------
# Project  (Business idea context — shared by all agents/chat)
# ---------------------------------------------------------------------------


class Project(Base):
    """
    A Project holds the persistent business context.
    All AI agents and chat sessions read from this — users NEVER re-enter their idea.
    """

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    workspace_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    business_idea: Mapped[str] = mapped_column(Text, nullable=False)
    target_audience: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    niche: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    pricing: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    revenue_goal: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    emoji: Mapped[str] = mapped_column(String(10), default="💡", nullable=False)

    # Stage State Machine
    # IDEATION | VALIDATION | ICP_DEFINED | FUNNEL_BUILT | LEADS_CAPTURED | OUTREACH_ACTIVE | OPTIMIZING | SCALING
    stage: Mapped[str] = mapped_column(String(50), default="IDEATION", nullable=False, index=True)

    # Hybrid Automation Control
    automation_level: Mapped[str] = mapped_column(String(20), default="full_auto", nullable=False) # manual|semi_auto|full_auto

    # Cached agent output — updated after each agent run
    cached_demand_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cached_revenue_forecast: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    workspace: Mapped["Workspace"] = relationship("Workspace", back_populates="projects")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(
        "ChatSession", back_populates="project", cascade="all, delete-orphan"
    )
    growth_goal: Mapped[Optional["GrowthGoal"]] = relationship(
        "GrowthGoal", back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    event_logs: Mapped[list["AgentEventLog"]] = relationship(
        "AgentEventLog", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["GrowthTask"]] = relationship(
        "GrowthTask", cascade="all, delete-orphan"
    )
    icps: Mapped[list["ICP"]] = relationship(
        "ICP", back_populates="project", cascade="all, delete-orphan"
    )
    landing_pages: Mapped[list["LandingPage"]] = relationship(
        "LandingPage", back_populates="project", cascade="all, delete-orphan"
    )
    landing_leads: Mapped[list["LandingLead"]] = relationship(
        "LandingLead", back_populates="project", cascade="all, delete-orphan"
    )
    forecasts: Mapped[list["ForecastHistory"]] = relationship(
        "ForecastHistory", back_populates="project", cascade="all, delete-orphan"
    )
    leads: Mapped[list["Lead"]] = relationship(
        "Lead", back_populates="project", cascade="all, delete-orphan"
    )
    campaigns: Mapped[list["Campaign"]] = relationship(
        "Campaign", back_populates="project", cascade="all, delete-orphan"
    )
    content_plans: Mapped[list["ContentPlan"]] = relationship(
        "ContentPlan", back_populates="project", cascade="all, delete-orphan"
    )
    market_reports: Mapped[list["IdeaReport"]] = relationship(
        "IdeaReport", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Project id={self.id!r} name={self.name!r}>"


# ---------------------------------------------------------------------------
# ChatSession  (A conversation thread within a Project)
# ---------------------------------------------------------------------------


class ChatSession(Base):
    """One chat thread inside a Project. A project can have many sessions."""

    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(300), default="New Chat", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    project: Mapped["Project"] = relationship("Project", back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="session", cascade="all, delete-orphan",
        order_by="ChatMessage.created_at"
    )

    def __repr__(self) -> str:
        return f"<ChatSession id={self.id!r} title={self.title!r}>"


# ---------------------------------------------------------------------------
# ChatMessage  (Individual message in a chat session)
# ---------------------------------------------------------------------------


class ChatMessage(Base):
    """
    One message in a chat session.

    role:
      user      — human message
      assistant — AI response
      tool      — result of a tool call (logged for transparency)
      system    — injected context (not shown to user)
    """

    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user|assistant|tool|system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tool_calls: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)  # [{name, result}]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )

    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")

    def __repr__(self) -> str:
        return f"<ChatMessage role={self.role!r} len={len(self.content)}>"


# ---------------------------------------------------------------------------
# ICP (Ideal Customer Profile) - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class ICP(Base):
    """Structured Ideal Customer Profiles for a project."""
    __tablename__ = "icps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    segment_name: Mapped[str] = mapped_column(String(200), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Structured JSON data
    demographics: Mapped[Any] = mapped_column(JSON, nullable=False)
    psychographics: Mapped[Any] = mapped_column(JSON, nullable=False)
    buying_behavior: Mapped[Any] = mapped_column(JSON, nullable=False)
    price_sensitivity: Mapped[str] = mapped_column(String(100), nullable=False)
    primary_pain_points: Mapped[Any] = mapped_column(JSON, nullable=False)
    communication_preferences: Mapped[Any] = mapped_column(JSON, nullable=False)
    acquisition_channels: Mapped[Any] = mapped_column(JSON, nullable=False)
    
    market_size_estimate: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    prioritization_score: Mapped[int] = mapped_column(Integer, default=0)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="icps")


# ---------------------------------------------------------------------------
# LandingPage - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class LandingPage(Base):
    """Structured landing page schema and history."""
    __tablename__ = "landing_pages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(20), default="draft") # draft | published
    
    # Structured Schema
    hero_section: Mapped[Any] = mapped_column(JSON, nullable=False)
    problem_section: Mapped[Any] = mapped_column(JSON, nullable=False)
    solution_section: Mapped[Any] = mapped_column(JSON, nullable=False)
    feature_list: Mapped[Any] = mapped_column(JSON, nullable=False)
    pricing_section: Mapped[Any] = mapped_column(JSON, nullable=False)
    testimonials: Mapped[Any] = mapped_column(JSON, nullable=False)
    faq_section: Mapped[Any] = mapped_column(JSON, nullable=False)
    call_to_action: Mapped[Any] = mapped_column(JSON, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    @property
    def schema_json(self) -> dict:
        """Aggregate all sections into one JSON object."""
        return {
            "hero_section": self.hero_section,
            "problem_section": self.problem_section,
            "solution_section": self.solution_section,
            "feature_list": self.feature_list,
            "pricing_section": self.pricing_section,
            "testimonials": self.testimonials,
            "faq_section": self.faq_section,
            "call_to_action": self.call_to_action
        }

    project: Mapped["Project"] = relationship("Project", back_populates="landing_pages")


# ---------------------------------------------------------------------------
# LandingLead - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class LandingLead(Base):
    """Leads captured directly via landing pages."""
    __tablename__ = "landing_leads"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    interest_score: Mapped[int] = mapped_column(Integer, default=0)
    
    # NEW | CONTACTED | REPLIED | CONVERTED | LOST
    status: Mapped[str] = mapped_column(String(20), default="NEW", nullable=False, index=True)
    segment: Mapped[Optional[str]] = mapped_column(String(50), nullable=True) # HOT | WARM | COLD
    
    custom_fields: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="landing_leads")


# ---------------------------------------------------------------------------
# ForecastHistory - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class ForecastHistory(Base):
    """Historical revenue forecasts for tracking improvement/regression."""
    __tablename__ = "forecast_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    projected_monthly_revenue: Mapped[float] = mapped_column(Float, nullable=False)
    projected_quarterly_revenue: Mapped[float] = mapped_column(Float, nullable=False)
    revenue_gap_to_goal: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Scenario Analysis
    low_scenario: Mapped[float] = mapped_column(Float, nullable=False)
    expected_scenario: Mapped[float] = mapped_column(Float, nullable=False)
    high_scenario: Mapped[float] = mapped_column(Float, nullable=False)
    
    inputs: Mapped[Any] = mapped_column(JSON, nullable=False) # lead_count, conversion_rate, etc.
    
    probability_of_goal_achievement: Mapped[float] = mapped_column(Float, default=0.0)
    days_to_goal_estimate: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    growth_velocity_score: Mapped[float] = mapped_column(Float, default=0.0)
    risk_level: Mapped[str] = mapped_column(String(20), default="MEDIUM") # LOW | MEDIUM | HIGH

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="forecasts")


# ---------------------------------------------------------------------------
# ContentPlan - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class ContentPlan(Base):
    """
    Persistent 30-day content strategy.
    Transitioning Content Agent from 'plan-only' to 'execute'.
    """
    __tablename__ = "content_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # Structured Plan
    blog_topics: Mapped[Any] = mapped_column(JSON, nullable=False)
    linkedin_posts: Mapped[Any] = mapped_column(JSON, nullable=False)
    twitter_threads: Mapped[Any] = mapped_column(JSON, nullable=False)
    seo_keywords: Mapped[Any] = mapped_column(JSON, nullable=False)
    weekly_calendar: Mapped[str] = mapped_column(Text, nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="content_plans")


# ---------------------------------------------------------------------------
# LeadSource - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class LeadSource(Base):
    """Tracks sources of leads for attribution."""
    __tablename__ = "lead_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_type: Mapped[str] = mapped_column(String(50), nullable=False) # landing | social | manual_upload
    metadata_json: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


# ---------------------------------------------------------------------------
# SocialAccount - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class SocialAccount(Base):
    """Encrypted OAuth credentials for Social APIs."""
    __tablename__ = "social_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False) # instagram | linkedin | twitter
    encrypted_access_token: Mapped[str] = mapped_column(Text, nullable=False)
    encrypted_refresh_token: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


# ---------------------------------------------------------------------------
# PostQueue - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class PostQueue(Base):
    """Scheduled social media posts."""
    __tablename__ = "post_queue"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    media_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    scheduled_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="PENDING") # PENDING | SENT | FAILED
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


# ---------------------------------------------------------------------------
# SocialAnalytics - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class SocialAnalytics(Base):
    """Performance metrics for social posts."""
    __tablename__ = "social_analytics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    post_id: Mapped[str] = mapped_column(String(100), nullable=False)
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    engagement: Mapped[int] = mapped_column(Integer, default=0)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


# ---------------------------------------------------------------------------
# FailureReport - (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class FailureReport(Base):
    """Deterministic bottleneck reports for business health."""
    __tablename__ = "failure_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[str] = mapped_column(String(100), nullable=False) # acquisition_bottleneck | messaging_bottleneck | etc
    severity: Mapped[str] = mapped_column(String(20), default="MEDIUM") # LOW | MEDIUM | HIGH | CRITICAL
    root_cause: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_fix: Mapped[str] = mapped_column(Text, nullable=False)
    automation_suggestion: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    
    def __repr__(self) -> str:
        return f"<FailureReport project={self.project_id!r} type={self.type!r}>"


