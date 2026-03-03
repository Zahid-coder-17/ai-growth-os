"""
schemas.py
----------
All Pydantic request / response models for AI Growth OS v0.4.0.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------------------------------------------------------------
# Idea Validation – Request
# ---------------------------------------------------------------------------


class IdeaValidationRequest(BaseModel):
    """Payload accepted by POST /api/v1/validate-idea."""

    idea: str = Field(..., min_length=3, max_length=500)
    target_market: Optional[str] = Field(default=None, max_length=200)
    competitor_urls: Optional[List[str]] = Field(
        default_factory=list,
        description="Up to 5 competitor website URLs to reverse-engineer.",
    )
    # Revenue Potential Estimator inputs
    estimated_price: Optional[float] = Field(default=29.0, description="Estimated monthly price ($)")
    conversion_rate: Optional[float] = Field(default=3.0, description="Assumed conversion % (2–5)")


# ---------------------------------------------------------------------------
# Internal data containers
# ---------------------------------------------------------------------------


class ScrapedData(BaseModel):
    documents: List[str] = Field(default_factory=list)
    source: str = "reddit"


class CompetitorData(BaseModel):
    """Structured data extracted from a single competitor website."""

    url: str
    features: List[str] = Field(default_factory=list)
    pricing_mentions: List[str] = Field(default_factory=list)
    positioning_keywords: List[str] = Field(default_factory=list)
    raw_text: str = ""


class MLMetrics(BaseModel):
    demand_score: float
    top_keywords: List[str]
    document_count: int
    avg_document_length: float


# ---------------------------------------------------------------------------
# Revenue Potential + Saturation (v0.4)
# ---------------------------------------------------------------------------


class RevenuePotential(BaseModel):
    tam_estimate: float
    monthly_revenue_potential: float
    confidence_score: str  # Low | Medium | High


class SaturationResult(BaseModel):
    index: str  # Blue Ocean | Moderate | Saturated
    competitor_count: int
    demand_signals: float


# ---------------------------------------------------------------------------
# Idea Validation – Response
# ---------------------------------------------------------------------------


class IdeaValidationResponse(BaseModel):
    """Full response returned by POST /api/v1/validate-idea."""

    job_id: str
    report_id: Optional[str] = None
    metrics: MLMetrics
    retrieved_insights: List[str]
    competitor_analysis: List[CompetitorData] = Field(default_factory=list)
    strategy_report: str
    # v0.4
    revenue_potential: Optional[RevenuePotential] = None
    saturation: Optional[SaturationResult] = None
    seven_day_plan: Optional[List[str]] = None


# ---------------------------------------------------------------------------
# Market Trend (v0.4)
# ---------------------------------------------------------------------------


class MarketSnapshotOut(BaseModel):
    id: str
    idea_id: str
    demand_score: float
    revenue_estimate: Optional[float]
    saturation_index: Optional[str]
    confidence_score: Optional[str]
    monthly_revenue_potential: Optional[float]
    tam_estimate: Optional[float]
    competitor_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class MarketTrendResponse(BaseModel):
    idea_id: str
    idea_text: str
    snapshots: List[MarketSnapshotOut]


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    name: Optional[str] = Field(None, max_length=200)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserInfo(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    plan: Optional[str] = "free"
    created_at: Optional[datetime] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


class ReportSummary(BaseModel):
    id: str
    idea: str
    target_market: Optional[str]
    demand_score: Optional[float]
    revenue_estimate: Optional[float]
    saturation_index: Optional[str]
    created_at: datetime


class UserDashboardResponse(BaseModel):
    reports: List[ReportSummary]
    usage_this_month: int


# ---------------------------------------------------------------------------
# Agent Shared
# ---------------------------------------------------------------------------


class AgentUsage(BaseModel):
    agent_runs_this_month: int


# ---------------------------------------------------------------------------
# Lead Generation Agent (v0.4 upgrades)
# ---------------------------------------------------------------------------


class LeadGenRequest(BaseModel):
    idea: str = Field(..., min_length=3, max_length=500)
    target_market: str = Field(..., min_length=2, max_length=200)
    geography: Optional[str] = Field(default="", max_length=100)


class LeadGenResponse(BaseModel):
    icp: Optional[Any] = None
    lead_channels: Optional[Any] = None
    customer_segments: Optional[Any] = None
    lead_magnets: List[str] = Field(default_factory=list)
    outreach_strategy: str = ""
    raw_response: Optional[str] = None
    job_id: str = ""


# ---------------------------------------------------------------------------
# Lead CRM (v0.4)
# ---------------------------------------------------------------------------


class LeadCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    company: Optional[str] = Field(default=None, max_length=200)
    segment: Optional[str] = Field(default=None, max_length=100)
    source: Optional[str] = Field(default=None, max_length=100)
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    llm_intent_score: Optional[float] = Field(default=50.0, ge=0, le=100)


class LeadUpdateRequest(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    engagement_score: Optional[float] = Field(default=None, ge=0, le=100)
    conversion_probability: Optional[float] = Field(default=None, ge=0, le=100)
    reply_received: Optional[bool] = None
    converted: Optional[bool] = None


class LeadOut(BaseModel):
    id: str
    name: str
    email: str
    company: Optional[str]
    segment: Optional[str]
    source: Optional[str]
    interest_score: float
    conversion_probability: float
    status: str
    emails_sent: int
    replies_received: int
    last_contacted: Optional[datetime]
    notes: Optional[str]
    tags: Optional[Any]
    created_at: datetime

    class Config:
        from_attributes = True


class LeadAnalyticsResponse(BaseModel):
    total_leads: int
    cold_pct: float
    warm_pct: float
    hot_pct: float
    converted_pct: float
    hot_leads: List[LeadOut]
    avg_interest_score: float
    avg_conversion_probability: float


# ---------------------------------------------------------------------------
# Communication Agent (v0.4 upgrades)
# ---------------------------------------------------------------------------


class CommunicationRequest(BaseModel):
    idea: str = Field(..., min_length=3, max_length=500)
    target_audience: str = Field(..., min_length=2, max_length=200)
    channel: str = Field(..., description="email | linkedin | twitter | cold_dm | product_hunt")
    tone: str = Field(..., description="professional | casual | friendly | urgent")
    pain_point: Optional[str] = Field(default="", max_length=300)
    lead_id: Optional[str] = Field(default=None, description="Optionally attach to a lead")
    save_as_template: Optional[bool] = Field(default=False)
    template_name: Optional[str] = Field(default=None, max_length=200)


class CommunicationResponse(BaseModel):
    subject: str = ""
    hook: str = ""
    body: str = ""
    cta: str = ""
    follow_up: str = ""
    social_post: str = ""
    raw_response: Optional[str] = None
    job_id: str = ""
    template_id: Optional[str] = None


# ---------------------------------------------------------------------------
# Email Log + Template (v0.4)
# ---------------------------------------------------------------------------


class EmailLogCreate(BaseModel):
    lead_id: str
    template_id: Optional[str] = None
    campaign_id: Optional[str] = None
    step_number: int = 1


class EmailLogUpdate(BaseModel):
    reply_received: bool = False
    converted: bool = False
    objection_type: Optional[str] = None
    objection_response: Optional[str] = None


class EmailAccountCreate(BaseModel):
    smtp_host: str
    smtp_port: int
    email: str
    password: str
    provider: str = "smtp"
    daily_limit: int = 50

class EmailAccountOut(BaseModel):
    id: str
    email: str
    provider: str
    daily_limit: int
    active_status: bool
    created_at: datetime

    class Config:
        from_attributes = True


class EmailLogOut(BaseModel):
    id: str
    lead_id: str
    template_id: Optional[str]
    sent_at: datetime
    reply_received: bool
    converted: bool
    step_number: int
    objection_type: Optional[str]

    class Config:
        from_attributes = True


class EmailTemplateOut(BaseModel):
    id: str
    name: str
    channel: str
    tone: str
    subject: Optional[str]
    send_count: int
    reply_rate: float
    conversion_rate: float
    template_score: float
    created_at: datetime

    class Config:
        from_attributes = True


class ObjectionClassifyRequest(BaseModel):
    lead_id: str
    reply_text: str


class ObjectionClassifyResponse(BaseModel):
    objection_type: str
    tailored_response: str


# ---------------------------------------------------------------------------
# Campaign (v0.4)
# ---------------------------------------------------------------------------


class CampaignStep(BaseModel):
    step: int
    days_offset: int
    subject: str
    body: str
    cta: str


class CampaignCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    idea: str = Field(..., min_length=3, max_length=500)
    target_audience: str
    channel: str = "email"
    tone: str = "professional"
    daily_send_limit: int = Field(default=50, ge=1, le=500)


class CampaignOut(BaseModel):
    id: str
    name: str
    idea: str
    status: str
    total_leads: int
    completed_leads: int
    daily_send_limit: int
    sends_today: int
    steps: Optional[Any]
    created_at: datetime

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Content Strategy Agent
# ---------------------------------------------------------------------------


class ContentRequest(BaseModel):
    idea: str = Field(..., min_length=3, max_length=500)
    target_market: str = Field(..., min_length=2, max_length=200)
    goals: List[str] = Field(
        default_factory=lambda: ["awareness", "leads"],
        description="e.g. awareness | leads | sales | retention",
    )


class ContentResponse(BaseModel):
    blog_topics: Optional[Any] = None
    linkedin_posts: List[str] = Field(default_factory=list)
    twitter_threads: Optional[Any] = None
    seo_keywords: List[str] = Field(default_factory=list)
    weekly_calendar: str = ""
    raw_response: Optional[str] = None
    job_id: str = ""


# ---------------------------------------------------------------------------
# Predictive Analytics (v0.4)
# ---------------------------------------------------------------------------


class AnalyticsRequest(BaseModel):
    """Input metrics for the predictive analytics agent."""
    lead_count: int = Field(..., ge=0)
    reply_rate: float = Field(..., ge=0, le=100)
    conversion_rate: float = Field(..., ge=0, le=100)
    avg_price: float = Field(default=29.0, ge=0)
    segment_distribution: Optional[Dict[str, float]] = None


class FeatureImportance(BaseModel):
    feature: str
    importance: float


class BottleneckAnalysis(BaseModel):
    primary_bottleneck: str
    issue: str
    recommendation: str


class RevenueForecast(BaseModel):
    predicted_conversion_rate: float
    forecasted_revenue_30d: float
    lead_count: int
    avg_price: float
    confidence: str  # Low | Medium | High


class OptimizationAction(BaseModel):
    priority: int
    action: str
    expected_impact: str


class AnalyticsResponse(BaseModel):
    job_id: str
    predicted_conversion_rate: float
    confidence: str
    feature_importances: List[FeatureImportance]
    revenue_forecast: RevenueForecast
    bottleneck: BottleneckAnalysis
    optimization_actions: List[OptimizationAction]
    model_used: str = "RandomForest"

    model_config = ConfigDict(protected_namespaces=())


# ---------------------------------------------------------------------------
# Growth Dashboard (v0.4)
# ---------------------------------------------------------------------------


class GrowthOverviewResponse(BaseModel):
    """Unified growth dashboard — GET /api/v1/growth/overview"""
    market_potential: Optional[float]
    current_revenue_estimate: Optional[float]
    forecast_30d: Optional[float]
    bottleneck: Optional[str]
    hot_leads: List[LeadOut]
    lead_analytics: LeadAnalyticsResponse
    top_template: Optional[EmailTemplateOut]
    recommended_next_action: str


# ---------------------------------------------------------------------------
# ICP (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class ICPCreate(BaseModel):
    segment_name: str
    demographics: Dict[str, Any]
    psychographics: Dict[str, Any]
    buying_behavior: Dict[str, Any]
    price_sensitivity: str
    primary_pain_points: List[str]
    communication_preferences: List[str]
    acquisition_channels: List[str]
    market_size_estimate: Optional[str] = None
    prioritization_score: int = 0
    is_primary: bool = False

class ICPOut(ICPCreate):
    id: str
    project_id: str
    created_at: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Landing Page (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class LandingPageSchema(BaseModel):
    hero_section: Dict[str, Any]
    problem_section: Dict[str, Any]
    solution_section: Dict[str, Any]
    feature_list: List[Dict[str, Any]]
    pricing_section: Dict[str, Any]
    testimonials: List[Dict[str, Any]]
    faq_section: List[Dict[str, Any]]
    call_to_action: Dict[str, Any]

class LandingPageCreate(LandingPageSchema):
    status: str = "draft"

class LandingPageOut(LandingPageSchema):
    id: str
    project_id: str
    version: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Landing Lead (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class LandingLeadCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    source: Optional[str] = "landing_page"

class LandingLeadOut(BaseModel):
    id: str
    project_id: str
    name: str
    email: str
    phone: Optional[str]
    source: Optional[str]
    interest_score: int
    status: str
    custom_fields: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Revenue Forecast (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class ForecastCreate(BaseModel):
    projected_monthly_revenue: float
    projected_quarterly_revenue: float
    revenue_gap_to_goal: float
    low_scenario: float
    expected_scenario: float
    high_scenario: float
    inputs: Dict[str, Any]
    probability_of_goal_achievement: float
    days_to_goal_estimate: Optional[int]
    growth_velocity_score: float
    risk_level: str

class ForecastOut(ForecastCreate):
    id: str
    project_id: str
    created_at: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Bottleneck Detection (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class BottleneckOut(BaseModel):
    bottleneck_type: str # acquisition | messaging | pricing | pm_fit
    severity_level: str # low | moderate | high | critical
    issue: str
    recommended_next_action: str
    metrics_analyzed: Dict[str, Any]
    timestamp: datetime

# ---------------------------------------------------------------------------
# Content Plan (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class ContentPlanOut(BaseModel):
    id: str
    project_id: str
    blog_topics: List[Dict[str, Any]]
    linkedin_posts: List[str]
    twitter_threads: List[Dict[str, Any]]
    seo_keywords: List[str]
    weekly_calendar: str
    created_at: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Lead Source (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class LeadSourceOut(BaseModel):
    id: str
    project_id: str
    source_type: str
    metadata_json: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Social Integration (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class SocialAccountCreate(BaseModel):
    platform: str
    access_token: str
    refresh_token: Optional[str] = None
    expires_at: Optional[datetime] = None

class SocialAccountOut(BaseModel):
    id: str
    platform: str
    expires_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class PostQueueCreate(BaseModel):
    platform: str
    content: str
    media_url: Optional[str] = None
    scheduled_time: datetime

class PostQueueOut(BaseModel):
    id: str
    platform: str
    content: str
    media_url: Optional[str]
    scheduled_time: datetime
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class SocialAnalyticsOut(BaseModel):
    id: str
    post_id: str
    platform: str
    impressions: int
    engagement: int
    timestamp: datetime

    class Config:
        from_attributes = True

# ---------------------------------------------------------------------------
# Failure Detection (v0.5 SaaS Lifecycle)
# ---------------------------------------------------------------------------

class FailureReportOut(BaseModel):
    id: str
    project_id: str
    type: str
    severity: str
    root_cause: str
    recommended_fix: str
    automation_suggestion: Optional[Any]
    created_at: datetime

    class Config:
        from_attributes = True
