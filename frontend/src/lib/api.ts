import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({ baseURL: API_URL });

// Attach JWT from localStorage on every request
api.interceptors.request.use((config) => {
    if (typeof window !== "undefined") {
        const token = localStorage.getItem("token");
        if (token) config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Handle 401 response (Unauthorized) — clear session and redirect to login
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            if (typeof window !== "undefined") {
                localStorage.removeItem("token");
                localStorage.removeItem("user");
                // Avoid infinite redirect if already on login page
                if (!window.location.pathname.includes("/login") && !window.location.pathname.includes("/register")) {
                    window.location.href = "/login?session_expired=true";
                }
            }
        }
        return Promise.reject(error);
    }
);

// ─── Types ────────────────────────────────────────────────────

export interface MLMetrics {
    demand_score: number;
    top_keywords: string[];
    document_count: number;
    avg_document_length: number;
}

export interface CompetitorData {
    url: string;
    features: string[];
    pricing_mentions: string[];
    positioning_keywords: string[];
}

export interface RevenuePotential {
    tam_estimate: number;
    monthly_revenue_potential: number;
    confidence_score: "Low" | "Medium" | "High";
}

export interface SaturationResult {
    index: "Blue Ocean" | "Moderate" | "Saturated";
    competitor_count: number;
    demand_signals: number;
}

export interface ValidationResult {
    job_id: string;
    report_id?: string;
    metrics: MLMetrics;
    retrieved_insights: string[];
    competitor_analysis: CompetitorData[];
    strategy_report: string;
    revenue_potential?: RevenuePotential;
    saturation?: SaturationResult;
    seven_day_plan?: string[];
}

export interface ReportSummary {
    id: string;
    idea: string;
    target_market: string | null;
    demand_score: number | null;
    revenue_estimate: number | null;
    saturation_index: string | null;
    created_at: string;
}

export interface DashboardData {
    reports: ReportSummary[];
    usage_this_month: number;
}

export interface UserInfo {
    id: string;
    email: string;
    name?: string;
    plan?: string;
}

export interface AuthResponse {
    access_token: string;
    token_type: string;
    user: UserInfo;
}

// ─── Lead CRM Types ───────────────────────────────────────────

export interface Lead {
    id: string;
    name: string;
    email: string;
    company?: string;
    segment?: string;
    source?: string;
    interest_score: number;
    conversion_probability: number;
    status: "cold" | "warm" | "hot" | "converted" | "lost";
    emails_sent: number;
    replies_received: number;
    last_contacted?: string;
    notes?: string;
    tags?: string[];
    created_at: string;
}

export interface LeadAnalytics {
    total_leads: number;
    cold_pct: number;
    warm_pct: number;
    hot_pct: number;
    converted_pct: number;
    hot_leads: Lead[];
    avg_interest_score: number;
    avg_conversion_probability: number;
}

export interface LeadCreatePayload {
    name: string;
    email: string;
    company?: string;
    segment?: string;
    source?: string;
    notes?: string;
    tags?: string[];
    llm_intent_score?: number;
}

// ─── Analytics Types ──────────────────────────────────────────

export interface FeatureImportance {
    feature: string;
    importance: number;
}

export interface RevenueForecast {
    predicted_conversion_rate: number;
    forecasted_revenue_30d: number;
    lead_count: number;
    avg_price: number;
    confidence: "Low" | "Medium" | "High";
}

export interface BottleneckAnalysis {
    primary_bottleneck: string;
    issue: string;
    recommendation: string;
}

export interface OptimizationAction {
    priority: number;
    action: string;
    expected_impact: string;
}

export interface AnalyticsResult {
    job_id: string;
    predicted_conversion_rate: number;
    confidence: string;
    feature_importances: FeatureImportance[];
    revenue_forecast: RevenueForecast;
    bottleneck: BottleneckAnalysis;
    optimization_actions: OptimizationAction[];
    model_used: string;
}

// ─── Email Template Types ──────────────────────────────────────

export interface EmailTemplate {
    id: string;
    name: string;
    channel: string;
    tone: string;
    subject?: string;
    send_count: number;
    reply_rate: number;
    conversion_rate: number;
    template_score: number;
    created_at: string;
}

// ─── Campaign Types ────────────────────────────────────────────

export interface Campaign {
    id: string;
    name: string;
    idea: string;
    status: string;
    total_leads: number;
    completed_leads: number;
    daily_send_limit: number;
    sends_today: number;
    steps?: any[];
    created_at: string;
}

// ─── Growth Dashboard Types ────────────────────────────────────

export interface GrowthOverview {
    market_potential?: number;
    current_revenue_estimate?: number;
    forecast_30d?: number;
    bottleneck?: string;
    hot_leads: Lead[];
    lead_analytics: LeadAnalytics;
    top_template?: EmailTemplate;
    recommended_next_action: string;
}

// ─── Market Snapshot ──────────────────────────────────────────

export interface MarketSnapshot {
    id: string;
    idea_id: string;
    demand_score: number;
    revenue_estimate?: number;
    saturation_index?: string;
    confidence_score?: string;
    monthly_revenue_potential?: number;
    tam_estimate?: number;
    competitor_count: number;
    created_at: string;
}

export interface MarketTrend {
    idea_id: string;
    idea_text: string;
    snapshots: MarketSnapshot[];
}

// ─── Workspace & Project Types ────────────────────────────────

export interface Workspace {
    id: string;
    user_id: string;
    name: string;
    description?: string;
    emoji: string;
    created_at: string;
}

export interface Project {
    id: string;
    workspace_id: string;
    name: string;
    business_idea: string;
    target_audience?: string;
    niche?: string;
    pricing?: string;
    revenue_goal?: number;
    emoji: string;
    automation_level: "manual" | "semi_auto" | "full_auto";
    cached_demand_score?: number;
    cached_revenue_forecast?: number;
    created_at: string;
}

export interface ChatSession {
    id: string;
    project_id: string;
    title: string;
    created_at: string;
}

export interface ChatMessage {
    id: string;
    session_id: string;
    role: "user" | "assistant" | "tool" | "system";
    content: string;
    tool_calls?: any[];
    created_at: string;
}

// ─── Lifecycle Engine Types ──────────────────────────────────

export interface ICP {
    id: string;
    project_id: string;
    segment_name: string;
    is_primary: boolean;
    demographics: any;
    psychographics: any;
    buying_behavior: any;
    price_sensitivity: string;
    primary_pain_points: string[];
    communication_preferences: string[];
    acquisition_channels: string[];
    market_size_estimate?: string;
    prioritization_score: number;
    created_at: string;
}

export interface LandingPage {
    id: string;
    project_id: string;
    version: number;
    status: string;
    hero_section: any;
    problem_section: any;
    solution_section: any;
    feature_list: any[];
    pricing_section: any;
    testimonials: any[];
    faq_section: any[];
    call_to_action: any;
    created_at: string;
}

export interface Forecast {
    id: string;
    project_id: string;
    projected_monthly_revenue: number;
    projected_quarterly_revenue: number;
    revenue_gap_to_goal: number;
    low_scenario: number;
    expected_scenario: number;
    high_scenario: number;
    inputs: any;
    created_at: string;
}

export interface Bottleneck {
    bottleneck_type: "acquisition" | "messaging" | "pricing" | "pm_fit";
    severity_level: "low" | "moderate" | "high" | "critical";
    issue: string;
    recommended_next_action: string;
    metrics_analyzed: any;
    timestamp: string;
}

export interface OutreachPackage {
    email_sequence: { step: number; subject: string; body: string }[];
    social_dm_variant: string;
    subject_lines: string[];
    call_to_action_variants: string[];
}

// ─── Auth ─────────────────────────────────────────────────────

export const register = (email: string, password: string, name?: string) =>
    api.post<AuthResponse>("/api/v1/auth/register", { email, password, name });

export const login = (email: string, password: string) =>
    api.post<AuthResponse>("/api/v1/auth/login", { email, password });

// ─── Market Intelligence ──────────────────────────────────────

export interface ValidatePayload {
    idea: string;
    target_market?: string;
    competitor_urls?: string[];
    estimated_price?: number;
    conversion_rate?: number;
}

export const validateIdea = (payload: ValidatePayload) =>
    api.post<ValidationResult>("/api/v1/validate-idea", payload);

// ─── Reports ──────────────────────────────────────────────────

export const getReports = () => api.get<DashboardData>("/api/v1/reports");

// ─── Lead CRM ─────────────────────────────────────────────────

export const createLead = (payload: LeadCreatePayload) =>
    api.post<Lead>("/api/v1/leads/", payload);

export const listLeads = (params?: { status?: string; segment?: string; limit?: number }) =>
    api.get<Lead[]>("/api/v1/leads/", { params });

export const getLead = (id: string) =>
    api.get<Lead>(`/api/v1/leads/${id}`);

export const updateLead = (id: string, payload: Partial<Lead> & { reply_received?: boolean; converted?: boolean }) =>
    api.put<Lead>(`/api/v1/leads/${id}`, payload);

export const deleteLead = (id: string) =>
    api.delete(`/api/v1/leads/${id}`);

export const getLeadAnalytics = () =>
    api.get<LeadAnalytics>("/api/v1/leads/analytics");

export const rescoreLead = (id: string, idea: string) =>
    api.post<Lead>(`/api/v1/leads/${id}/score`, null, { params: { idea } });

// ─── Analytics ────────────────────────────────────────────────

export interface AnalyticsPayload {
    lead_count: number;
    reply_rate: number;
    conversion_rate: number;
    avg_price?: number;
    segment_distribution?: Record<string, number>;
}

export const runAnalytics = (payload: AnalyticsPayload) =>
    api.post<AnalyticsResult>("/api/v1/analytics/predict", payload);

// ─── Growth Dashboard ─────────────────────────────────────────

export const getGrowthOverview = () =>
    api.get<GrowthOverview>("/api/v1/growth/overview");

// ─── Market Trend ─────────────────────────────────────────────

export const getMarketTrend = (ideaId: string) =>
    api.get<MarketTrend>(`/api/v1/market/trend/${ideaId}`);

// ─── Campaigns ────────────────────────────────────────────────

export interface CampaignCreatePayload {
    name: string;
    idea: string;
    target_audience: string;
    channel?: string;
    tone?: string;
    daily_send_limit?: number;
}

export const createCampaign = (payload: CampaignCreatePayload) =>
    api.post<Campaign>("/api/v1/campaigns/", payload);

export const listCampaigns = () =>
    api.get<Campaign[]>("/api/v1/campaigns/");

// ─── Email Templates ──────────────────────────────────────────

export const listTemplates = () =>
    api.get<EmailTemplate[]>("/api/v1/templates/");

// ─── Objection Classification ─────────────────────────────────

export const classifyObjection = (lead_id: string, reply_text: string) =>
    api.post<{ objection_type: string; tailored_response: string }>(
        "/api/v1/communication/classify-objection",
        { lead_id, reply_text }
    );

// ─── Workspaces ───────────────────────────────────────────────

export const listWorkspaces = () =>
    api.get<Workspace[]>("/api/v1/workspaces");

export const createWorkspace = (name: string, description: string, emoji: string = "🚀") =>
    api.post<Workspace>("/api/v1/workspaces", { name, description, emoji });

export const getWorkspace = (id: string) =>
    api.get<Workspace>(`/api/v1/workspaces/${id}`);

// ─── Projects ─────────────────────────────────────────────────

export const listProjects = (workspace_id: string) =>
    api.get<Project[]>(`/api/v1/workspaces/${workspace_id}/projects`);

export const createProject = (workspace_id: string, payload: any) =>
    api.post<Project>(`/api/v1/workspaces/${workspace_id}/projects`, payload);

export const getProject = (id: string) =>
    api.get<Project>(`/api/v1/projects/${id}`);

export const updateProject = (id: string, payload: Partial<Project>) =>
    api.patch<Project>(`/api/v1/projects/${id}`, payload);

export const deleteProject = (id: string) =>
    api.delete(`/api/v1/projects/${id}`);

// ─── Lifecycle Engine ─────────────────────────────────────────

export const generateICP = (projectId: string) =>
    api.post<ICP[]>(`/api/v1/lifecycle/${projectId}/icp`);

export const getICPs = (projectId: string) =>
    api.get<ICP[]>(`/api/v1/lifecycle/${projectId}/icp`);

export const generateLandingPage = (projectId: string) =>
    api.post<LandingPage>(`/api/v1/lifecycle/${projectId}/landing-page`);

export const getLandingPage = (projectId: string) =>
    api.get<LandingPage>(`/api/v1/lifecycle/${projectId}/landing-page`);

export const runForecast = (projectId: string) =>
    api.post<Forecast>(`/api/v1/lifecycle/${projectId}/forecast`);

export const getForecast = (projectId: string) =>
    api.get<Forecast>(`/api/v1/lifecycle/${projectId}/forecast`);

export const detectBottlenecks = (projectId: string) =>
    api.post<Bottleneck>(`/api/v1/lifecycle/${projectId}/bottlenecks`);

export const generateOutreach = (projectId: string) =>
    api.post<OutreachPackage>(`/api/v1/lifecycle/${projectId}/outreach`);

export const captureLandingLead = (projectId: string, data: { name: string; email: string; phone?: string; source?: string }) =>
    api.post<any>(`/api/v1/lifecycle/${projectId}/capture-lead`, data);

export const getProjectEvents = (projectId: string) =>
    api.get<any[]>(`/api/v1/projects/${projectId}/events`);

export const getProjectTasks = (projectId: string) =>
    api.get<any[]>(`/api/v1/projects/${projectId}/tasks`);

export const getProjectIntegrations = (projectId: string) =>
    api.get<Record<string, string>>(`/api/v1/projects/${projectId}/integrations`);

export const approveTask = (goalId: string, taskId: string) =>
    api.post(`/api/v1/goals/${goalId}/tasks/${taskId}/approve`);

export const rejectTask = (goalId: string, taskId: string) =>
    api.post(`/api/v1/goals/${goalId}/tasks/${taskId}/reject`);

// ─── Chat ─────────────────────────────────────────────────────

export const createChatSession = (projectId: string, title?: string) =>
    api.post<ChatSession>(`/api/v1/projects/${projectId}/chat/sessions`, { title });

export const listChatSessions = (projectId: string) =>
    api.get<ChatSession[]>(`/api/v1/projects/${projectId}/chat/sessions`);

export const sendChatMessage = (projectId: string, sessionId: string, message: string) =>
    api.post<any>(`/api/v1/projects/${projectId}/chat`, { message, session_id: sessionId });

export const getChatHistory = (sessionId: string) =>
    api.get<ChatMessage[]>(`/api/v1/chat/sessions/${sessionId}/messages`);

export const editChatMessage = (messageId: string, content: string) =>
    api.put<ChatMessage>(`/api/v1/chat/messages/${messageId}`, { content });

export const deleteChatMessage = (messageId: string) =>
    api.delete(`/api/v1/chat/messages/${messageId}`);

export default api;
