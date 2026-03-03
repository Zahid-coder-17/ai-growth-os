import logging
import inspect
from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable

from sqlalchemy.ext.asyncio import AsyncSession
from app.services.lifecycle_engine import LifecycleEngine

logger = logging.getLogger(__name__)


@dataclass
class Tool:
    name: str
    description: str
    params_schema: dict  # {param_name: description}
    handler: Callable  # (project, params: dict, db: AsyncSession) -> Awaitable[dict]


# ---------------------------------------------------------------------------
# Tool handlers (Now Async and tied to LifecycleEngine)
# ---------------------------------------------------------------------------


async def _validate_market(project: Any, params: dict, db: AsyncSession) -> dict:
    report = await LifecycleEngine.validate_market_persistent(project.id, db)
    return {
        "demand_score": report.demand_score,
        "niche": report.strategy_report,
        "revenue_potential": report.metrics.get("revenue_potential")
    }


async def _generate_icp(project: Any, params: dict, db: AsyncSession) -> dict:
    icps = await LifecycleEngine.generate_icp(project.id, db)
    return {"count": len(icps), "primary": icps[0].segment_name if icps else None}


async def _generate_outreach(project: Any, params: dict, db: AsyncSession) -> dict:
    return await LifecycleEngine.generate_outreach_package(project.id, db)


async def _generate_landing_page(project: Any, params: dict, db: AsyncSession) -> dict:
    lp = await LifecycleEngine.generate_landing_page(project.id, db)
    return {"id": lp.id, "version": lp.version}


async def _generate_content_plan(project: Any, params: dict, db: AsyncSession) -> dict:
    plan = await LifecycleEngine.generate_content_plan(project.id, db)
    return {
        "id": plan.id,
        "keywords_count": len(plan.seo_keywords),
        "weekly_calendar": plan.weekly_calendar
    }


async def _forecast_revenue(project: Any, params: dict, db: AsyncSession) -> dict:
    f = await LifecycleEngine.run_forecasting(project.id, db)
    return {
        "monthly_forecast": f.projected_monthly_revenue,
        "quarterly_forecast": f.projected_quarterly_revenue,
        "gap": f.revenue_gap_to_goal
    }


async def _detect_bottleneck(project: Any, params: dict, db: AsyncSession) -> dict:
    b = await LifecycleEngine.detect_bottlenecks(project.id, db)
    return {
        "type": b.bottleneck_type,
        "severity": b.severity_level,
        "recommendation": b.recommended_next_action
    }


async def _execute_outreach(project: Any, params: dict, db: AsyncSession) -> dict:
    return await LifecycleEngine.execute_outreach(project.id, db)


async def _auto_score_leads(project: Any, params: dict, db: AsyncSession) -> dict:
    return await LifecycleEngine.auto_score_leads(project.id, db)


async def _optimize_landing_page(project: Any, params: dict, db: AsyncSession) -> dict:
    return await LifecycleEngine.optimize_landing_page_auto(project.id, db)


async def _auto_update_forecast(project: Any, params: dict, db: AsyncSession) -> dict:
    return await LifecycleEngine.auto_update_forecast(project.id, db)


async def _instagram_post(project: Any, params: dict, db: AsyncSession) -> dict:
    from app.services.social_service import SocialService
    success = await SocialService.post_to_instagram(
        db, project.id, params.get("content", ""), params.get("media_url")
    )
    return {"status": "success" if success else "failed"}
    

async def _deploy_landing_page(project: Any, params: dict, db: AsyncSession) -> dict:
    from app.services.vercel_service import VercelService
    from app.models.db_models import LandingPage
    from sqlalchemy import select, desc
    
    # 1. Get the latest landing page schema for this project
    stmt = select(LandingPage).where(LandingPage.project_id == project.id).order_by(desc(LandingPage.version)).limit(1)
    res = await db.execute(stmt)
    lp = res.scalar_one_or_none()
    
    if not lp or not lp.schema_json:
        return {"status": "error", "message": "No landing page generated yet. Run generate_landing_page first."}
    
    # 2. Deploy to Vercel
    result = await VercelService.deploy_landing_page(project.id, project.name, lp.schema_json)
    return result



async def _update_project_context(project: Any, params: dict, db: AsyncSession) -> dict:
    await LifecycleEngine.update_project_context(project.id, params.get("updates", {}), db)
    return {"status": "success"}


async def _send_growth_email(project: Any, params: dict, db: AsyncSession) -> dict:
    from app.services.email_automation_service import EmailAutomationService
    recipient = params.get("to_email")
    subject = params.get("subject", f"Growth Update for {project.name}")
    content = params.get("content")
    
    if not recipient or not content:
        return {"status": "error", "message": "to_email and content are required."}
        
    success = await EmailAutomationService.send_transactional_email(recipient, subject, content)
    return {"status": "success" if success else "failed"}


async def _probabilistic_growth_analysis(project: Any, params: dict, db: AsyncSession) -> dict:
    from app.agents.probabilistic_analytics_agent import run_probabilistic_analysis
    
    # Defaults if LLM is lazy
    funnel_metrics = params.get("funnel_metrics", {
        "traffic": 1000,
        "leads": 50,
        "conversion_rate": 0.05,
        "avg_price": 49.0,
        "revenue": 2450.0
    })
    
    market_data = params.get("market_data", {
        "demand_score": project.cached_demand_score or 50,
        "competition_density": 0.5
    })
    
    return run_probabilistic_analysis(
        project_id=str(project.id),
        funnel_metrics=funnel_metrics,
        market_data=market_data,
        historical_distribution=params.get("historical_distribution"),
        prior_probabilities=params.get("prior_probabilities"),
        training_mode=params.get("training_mode", False)
    )


async def _growth_intelligence_auditor(project: Any, params: dict, db: AsyncSession) -> dict:
    from app.agents.growth_auditor import run_growth_audit
    
    return run_growth_audit(
        original_input=params.get("original_input", {}),
        analysis_output=params.get("analysis_output", {}),
        rag_sources=params.get("rag_sources", [])
    )


async def _update_bayesian_beliefs(project: Any, params: dict, db: AsyncSession) -> dict:
    return await LifecycleEngine.update_bayesian_beliefs(project.id, db)


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

REGISTRY: dict[str, Tool] = {
    "update_bayesian_beliefs": Tool(
        name="update_bayesian_beliefs",
        description="Force the engine to learn from actual revenue outcomes. Updates long-term Bayesian priors based on weekly revenue delta.",
        params_schema={},
        handler=_update_bayesian_beliefs,
    ),
    "growth_intelligence_auditor": Tool(
        name="growth_intelligence_auditor",
        description="Critically verifies growth analysis for math errors, hallucinations, and causal consistency. A skeptical auditor.",
        params_schema={
            "original_input": "The data fed into the analysis engine",
            "analysis_output": "The output from the growth analysis agent",
            "rag_sources": "Optional list of {source_id, content} for grounding check"
        },
        handler=_growth_intelligence_auditor,
    ),
    "probabilistic_growth_analysis": Tool(
        name="probabilistic_growth_analysis",
        description="Performs Bayesian bottleneck detection and revenue sensitivity analysis. Uses statistical deviation instead of fixed thresholds.",
        params_schema={
            "funnel_metrics": "Dict with traffic, leads, conversion_rate, avg_price, revenue",
            "training_mode": "Boolean to log training signal"
        },
        handler=_probabilistic_growth_analysis,
    ),
    "validate_market": Tool(
        name="validate_market",
        description="Assess market demand for the project's business idea. Returns demand_score 0-100, revenue potential, key risks and opportunities.",
        params_schema={},
        handler=_validate_market,
    ),
    "generate_icp": Tool(
        name="generate_icp",
        description="Generate 3 high-detail Ideal Customer Profiles (ICPs) and save them to the project context.",
        params_schema={},
        handler=_generate_icp,
    ),
    "generate_outreach": Tool(
        name="generate_outreach",
        description="Draft structured outreach package including email sequences and social DMs aligned to ICP.",
        params_schema={},
        handler=_generate_outreach,
    ),
    "generate_landing_page": Tool(
        name="generate_landing_page",
        description="Generate a high-converting structured landing page schema for the project.",
        params_schema={},
        handler=_generate_landing_page,
    ),
    "generate_content_plan": Tool(
        name="generate_content_plan",
        description="Create a 30-day content strategy with blog topics, LinkedIn hooks, Twitter threads, SEO keywords, and weekly calendar.",
        params_schema={"goals": "list of goals e.g. ['awareness', 'leads', 'sales']"},
        handler=_generate_content_plan,
    ),
    "forecast_revenue": Tool(
        name="forecast_revenue",
        description="Compute deterministic revenue forecast based on current lead count, conversion rate, and pricing.",
        params_schema={},
        handler=_forecast_revenue,
    ),
    "detect_bottleneck": Tool(
        name="detect_bottleneck",
        description="Identify professional-grade growth bottlenecks (Acquisition, Messaging, Pricing, PM-Fit) based on project data.",
        params_schema={},
        handler=_detect_bottleneck,
    ),
    "execute_outreach": Tool(
        name="execute_outreach",
        description="Automatically send the next batch of emails for active campaigns.",
        params_schema={},
        handler=_execute_outreach,
    ),
    "auto_score_leads": Tool(
        name="auto_score_leads",
        description="Score and segment all leads based on engagement and intent.",
        params_schema={},
        handler=_auto_score_leads,
    ),
    "optimize_landing_page": Tool(
        name="optimize_landing_page",
        description="Run landing page headline variants to improve conversion rate.",
        params_schema={},
        handler=_optimize_landing_page,
    ),
    "auto_update_forecast": Tool(
        name="auto_update_forecast",
        description="Update revenue forecast and trigger optimizations if gap is too large.",
        params_schema={},
        handler=_auto_update_forecast,
    ),
    "instagram_post": Tool(
        name="instagram_post",
        description="Publish a high-fidelity social post to Instagram Graph API.",
        params_schema={"content": "Post caption", "media_url": "Optional image/video URL"},
        handler=_instagram_post,
    ),
    "deploy_landing_page": Tool(
        name="deploy_landing_page",
        description="Deploy the generated landing page to Vercel.",
        params_schema={},
        handler=_deploy_landing_page,
    ),
    "send_growth_email": Tool(
        name="send_growth_email",
        description="Send an automated growth/outreach email to a lead or partner.",
        params_schema={"to_email": "Recipient address", "subject": "Email subject", "content": "Body text"},
        handler=_send_growth_email,
    ),
    "update_project_context": Tool(
        name="update_project_context",
        description="Update project metrics/idea (name, business_idea, niche, pricing, target_audience, revenue_goal) based on user pivot.",
        params_schema={"updates": "Dictionary of fields to change"},
        handler=_update_project_context,
    ),
}


def get_tools_description() -> str:
    """Format all tools as a readable list for the LLM system prompt."""
    lines = []
    for name, tool in REGISTRY.items():
        params = ", ".join(f"{k}: {v}" for k, v in tool.params_schema.items()) or "no parameters needed"
        lines.append(f"• {name}({params})\n  → {tool.description}")
    return "\n".join(lines)


async def execute_tool(name: str, project: Any, params: dict, db: AsyncSession) -> dict:
    """Execute a registered tool asynchronously."""
    tool = REGISTRY.get(name)
    if not tool:
        logger.warning("Unknown tool requested: %s", name)
        return {"error": f"Tool '{name}' not found in registry."}
    try:
        logger.info("Executing tool: %s params=%s", name, list(params.keys()))
        if inspect.iscoroutinefunction(tool.handler):
            result = await tool.handler(project, params, db)
        else:
            result = tool.handler(project, params)
        return result
    except Exception as exc:
        logger.exception("Tool %s failed: %s", name, exc)
        return {"error": str(exc)}
