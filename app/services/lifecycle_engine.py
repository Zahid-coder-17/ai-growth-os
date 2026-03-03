
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
from sqlalchemy import select, update, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import (
    Project, ICP, LandingPage, LandingLead, 
    ForecastHistory, AgentEventLog, Lead, GrowthTask, AgentRun, Workspace,
    ContentPlan, IdeaReport, AgentState
)
from app.models.schemas import (
    ICPCreate, ICPOut, LandingPageCreate, LandingPageOut, 
    ForecastCreate, ForecastOut, BottleneckOut, LandingLeadCreate
)
from app.agents.base_agent import call_llm_json

logger = logging.getLogger(__name__)

async def _call_llm_async(prompt: str, system: str = "") -> dict:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, call_llm_json, prompt, system)

class LifecycleEngine:
    """
    SaaS-level Lifecycle Engine for AI Growth OS v0.5.0.
    Handles persistent, structured, and deterministic business growth operations.
    """

    @staticmethod
    async def update_project_context(project_id: str, updates: dict, db: AsyncSession) -> Project:
        """Capability 0: Update project metadata based on conversation."""
        stmt = select(Project).where(Project.id == project_id)
        result = await db.execute(stmt)
        project = result.scalar_one_or_none()
        if not project:
            raise ValueError("Project not found")
        
        for key, val in updates.items():
            if hasattr(project, key) and val is not None:
                setattr(project, key, val)
        
        db.add(AgentEventLog(
            project_id=project_id,
            agent_name="Orchestrator",
            event_type="CONTEXT_UPDATED",
            payload=updates
        ))
        
        await db.commit()
        return project

    @staticmethod
    async def generate_icp(project_id: str, db: AsyncSession) -> List[ICPOut]:
        """Capability 2: Data-Driven ICP Generator (grounded in market Intel)."""
        # 1. Get project context
        stmt = select(Project).where(Project.id == project_id)
        result = await db.execute(stmt)
        project = result.scalar_one_or_none()
        if not project:
            raise ValueError("Project not found")

        # 1.a Fetch latest market report for grounding
        report_stmt = select(IdeaReport).where(IdeaReport.project_id == project_id).order_by(desc(IdeaReport.created_at)).limit(1)
        report_res = await db.execute(report_stmt)
        report = report_res.scalar_one_or_none()
        
        market_intel = ""
        if report:
            market_intel = f"\nMARKET INTELLIGENCE (Grounded Data):\nInsights: {report.retrieved_insights}\nStrategy: {report.strategy_report[:2000]}"

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="ICP_Generator", input_summary="Generating professional ICP assets"))

        # 2. Call LLM for structured segments
        prompt = f"""Generate 3 distinct, highly detailed Ideal Customer Profiles (ICP) for this business idea.
        
        BUSINESS IDEA: {project.business_idea}
        TARGET AUDIENCE: {project.target_audience or "Generic business users"}
        NICHE: {project.niche or "To be determined"}
        PRICING: {project.pricing or "To be determined"}
        {market_intel}

        For each segment, return structured JSON:
        {{
            "segments": [
                {{
                    "segment_name": "...",
                    "demographics": {{"age_range": "...", "job_titles": [...], "location": "..."}},
                    "psychographics": {{"goals": [...], "challenges": [...], "values": [...]}},
                    "buying_behavior": {{"decision_type": "...", "preferred_channels": [...]}},
                    "price_sensitivity": "low|medium|high",
                    "primary_pain_points": [...],
                    "communication_preferences": [...],
                    "acquisition_channels": [...],
                    "market_size_estimate": "...",
                    "prioritization_score": 1-100
                }}
            ]
        }}
        """
        
        llm_resp = await _call_llm_async(prompt)
        segments = llm_resp.get("segments", [])
        
        # ... (rest of function unchanged)

        
        icp_objects = []
        for i, seg in enumerate(segments):
            icp = ICP(
                project_id=project_id,
                segment_name=seg["segment_name"],
                is_primary=(i == 0), # First one is primary
                demographics=seg["demographics"],
                psychographics=seg["psychographics"],
                buying_behavior=seg["buying_behavior"],
                price_sensitivity=seg["price_sensitivity"],
                primary_pain_points=seg["primary_pain_points"],
                communication_preferences=seg["communication_preferences"],
                acquisition_channels=seg["acquisition_channels"],
                market_size_estimate=seg.get("market_size_estimate"),
                prioritization_score=seg.get("prioritization_score", 0)
            )
            db.add(icp)
            icp_objects.append(icp)
        
        db.add(AgentEventLog(
            project_id=project_id,
            agent_name="ICP_Generator",
            event_type="ICP_GENERATED",
            payload={"count": len(segments)}
        ))
        
        # Stage Transition: VALIDATION -> ICP_DEFINED
        if project.stage == "VALIDATION":
            project.stage = "ICP_DEFINED"
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="Orchestrator",
                event_type="STAGE_TRANSITION",
                payload={"from": "VALIDATION", "to": "ICP_DEFINED", "reason": "ICP generation completed"}
            ))

        await db.commit()
        # Re-fetch to return serialized models if needed, but here we return SQLAlchemy objects
        return icp_objects

    @staticmethod
    async def generate_landing_page(project_id: str, db: AsyncSession) -> LandingPage:
        """Capability 3: Structured Landing Page Generation."""
        stmt = select(Project).where(Project.id == project_id)
        result = await db.execute(stmt)
        project = result.scalar_one_or_none()
        if not project:
            raise ValueError("Project not found")

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="LP_Generator", input_summary="Generating high-converting landing page schema"))

        prompt = f"""Generate a high-converting landing page schema for this business.
        
        BUSINESS IDEA: {project.business_idea}
        PRICING: {project.pricing}
        
        Return structured JSON:
        {{
            "hero_section": {{"headline": "...", "subheadline": "...", "cta_text": "..."}},
            "problem_section": {{"title": "...", "pain_points": [...]}},
            "solution_section": {{"title": "...", "value_prop": "..."}},
            "feature_list": [{{ "title": "...", "description": "..." }}],
            "pricing_section": {{"tiers": [...] }},
            "testimonials": [{{ "name": "...", "quote": "..." }}],
            "faq_section": [{{ "question": "...", "answer": "..." }}],
            "call_to_action": {{"headline": "...", "button_text": "..."}}
        }}
        """
        
        llm_resp = await _call_llm_async(prompt)
        
        # Get latest version
        v_stmt = select(LandingPage).where(LandingPage.project_id == project_id).order_by(desc(LandingPage.version)).limit(1)
        v_res = await db.execute(v_stmt)
        latest = v_res.scalar_one_or_none()
        new_version = (latest.version + 1) if latest else 1

        lp = LandingPage(
            project_id=project_id,
            version=new_version,
            **llm_resp
        )
        db.add(lp)
        
        db.add(AgentEventLog(
            project_id=project_id,
            agent_name="LP_Generator",
            event_type="LP_GENERATED",
            payload={"version": new_version}
        ))
        
        # Stage Transition: ICP_DEFINED -> FUNNEL_BUILT
        if project.stage == "ICP_DEFINED":
            project.stage = "FUNNEL_BUILT"
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="Orchestrator",
                event_type="STAGE_TRANSITION",
                payload={"from": "ICP_DEFINED", "to": "FUNNEL_BUILT", "reason": "Landing page generation completed"}
            ))

        await db.commit()
        return lp

    @staticmethod
    async def capture_lead(project_id: str, data: LandingLeadCreate, db: AsyncSession) -> LandingLead:
        """Capability 4: Lead Capture System with Auto-Scoring & Orchestration."""
        
        # 0. Honeypot / Validation (Simplified)
        if hasattr(data, "honeypot") and data.honeypot:
            logger.warning("Spam detected via honeypot for project %s", project_id)
            raise ValueError("Spam detected")

        # 1. Scoring Logic
        score = 50
        if data.phone:
            score += 20
        # Business email detection
        if any(x in data.email.lower() for x in [".edu", ".org", "corp", "business", "inc"]):
            score += 15
            
        lead = LandingLead(
            project_id=project_id,
            name=data.name,
            email=data.email,
            phone=data.phone,
            source=data.source,
            interest_score=score,
            status="NEW",
            segment="HOT" if score >= 80 else "WARM" if score >= 50 else "COLD"
        )
        db.add(lead)
        
        # 2. Stage Transition: FUNNEL_BUILT -> LEADS_CAPTURED
        project = await db.get(Project, project_id)
        if project:
            if project.stage == "FUNNEL_BUILT":
                project.stage = "LEADS_CAPTURED"
                db.add(AgentEventLog(
                    project_id=project_id,
                    agent_name="Orchestrator",
                    event_type="STAGE_TRANSITION",
                    payload={"from": "FUNNEL_BUILT", "to": "LEADS_CAPTURED", "reason": "First lead captured"}
                ))
            
            # 3. Trigger Recalculations (Forecast + Analytics)
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="Lead_Capture",
                event_type="LEAD_CAPTURED",
                payload={"email": data.email, "score": score}
            ))

            # 4. API Glue: Notify Project Owner via SendGrid
            from app.services.email_automation_service import EmailAutomationService
            asyncio.create_task(EmailAutomationService.send_transactional_email(
                to_email=settings.from_email, # Notifying the founder/owner
                subject=f"🔥 New HOT Lead for {project.name}!",
                content=f"You just captured a new lead: {data.name} ({data.email}).\nInterest Score: {score}/100\nSource: {data.source or 'Landing Page'}"
            ))

        await db.commit()
        
        # Async trigger for orchestrator
        from app.agents.growth_orchestrator import GrowthOrchestrator
        asyncio.create_task(GrowthOrchestrator.tick(project_id))
        
        return lead

    @staticmethod
    async def run_forecasting(project_id: str, db: AsyncSession) -> ForecastHistory:
        """Capability 6: Deterministic Revenue Forecasting."""
        stmt = select(Project).where(Project.id == project_id)
        result = await db.execute(stmt)
        project = result.scalar_one_or_none()
        if not project:
            raise ValueError("Project not found")

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="Revenue_Forecaster", input_summary="Running revenue projections"))
        
        # Get lead count
        l_stmt = select(Lead).where(Lead.project_id == project_id)
        l_res = await db.execute(l_stmt)
        leads = l_res.scalars().all()
        lead_count = len(leads) or 10 # Default for new projects

        avg_price = 49.0 # Default
        if project.pricing and "$" in project.pricing:
            import re
            prices = re.findall(r'\d+', project.pricing)
            if prices:
                avg_price = float(prices[0])

        conv_rate = 0.03 # 3% baseline
        
        expected = lead_count * conv_rate * avg_price
        low = expected * 0.5
        high = expected * 2.0
        
        gap = (project.revenue_goal or 5000) - expected
        
        forecast = ForecastHistory(
            project_id=project_id,
            projected_monthly_revenue=round(expected, 2),
            projected_quarterly_revenue=round(expected * 3, 2),
            revenue_gap_to_goal=round(max(0, gap), 2),
            low_scenario=round(low, 2),
            expected_scenario=round(expected, 2),
            high_scenario=round(high, 2),
            inputs={
                "lead_count": lead_count,
                "conversion_rate": conv_rate,
                "avg_price": avg_price
            },
            probability_of_goal_achievement=round(min(100, (expected / (project.revenue_goal or 5000)) * 100), 1),
            days_to_goal_estimate=30 if expected < (project.revenue_goal or 5000) else 0,
            growth_velocity_score=round(min(10, (lead_count / 100) * 10), 1),
            risk_level="HIGH" if gap > (project.revenue_goal or 5000) * 0.5 else "MEDIUM"
        )
        db.add(forecast)
        
        # Update project cache
        project.cached_revenue_forecast = expected
        
        await db.commit()
        return forecast

    @staticmethod
    async def detect_bottlenecks(project_id: str, db: AsyncSession) -> BottleneckOut:
        """Capability 7: Probabilistic Bottleneck Detection (v0.6)."""
        from app.agents.probabilistic_analytics_agent import run_probabilistic_analysis
        from sqlalchemy.orm import selectinload
        
        project_res = await db.execute(
            select(Project)
            .options(selectinload(Project.growth_goal), selectinload(Project.workspace))
            .where(Project.id == project_id)
        )
        project = project_res.scalar_one_or_none()
        if not project: raise ValueError("Project not found")

        # Gather metrics
        l_res = await db.execute(select(Lead).where(Lead.project_id == project_id))
        leads_list = l_res.scalars().all()
        lead_count = len(leads_list)
        
        converted_count = len([l for l in leads_list if l.status == "CONVERTED"])
        conv_rate_decimal = (converted_count / lead_count) if lead_count > 0 else 0
        
        # Estimate traffic/CTR baseline
        potential_stmt = select(IdeaReport).where(IdeaReport.project_id == project_id).order_by(desc(IdeaReport.created_at)).limit(1)
        potential_res = await db.execute(potential_stmt)
        latest_report = potential_res.scalar_one_or_none()
        demand_score = project.cached_demand_score or (latest_report.demand_score if latest_report else 50)
        
        # Simulated traffic if not tracked (Demand * 10)
        traffic = (demand_score * 10) + (lead_count * 2) 
        
        # Pricing
        avg_price = 49.0
        if project.pricing:
            import re
            match = re.search(r'\$?(\d+)', project.pricing)
            if match: avg_price = float(match.group(1))

        funnel_metrics = {
            "traffic": int(traffic),
            "leads": lead_count,
            "conversion_rate": conv_rate_decimal,
            "avg_price": avg_price,
            "revenue": lead_count * conv_rate_decimal * avg_price
        }

        # Run Analysis
        # Fetch current Bayesian Beliefs (Priors) from AgentState
        priors = None
        agent_state = None
        
        if project.growth_goal:
            state_stmt = select(AgentState).where(
                AgentState.goal_id == project.growth_goal.id,
                AgentState.agent_name == "ProbabilisticAnalytics"
            )
            state_res = await db.execute(state_stmt)
            agent_state = state_res.scalar_one_or_none()
        
        if agent_state and agent_state.state_json:
            priors = agent_state.state_json.get("prior_probabilities")
        if not agent_state and project.growth_goal:
            # Initialize priors
            initial_priors = {
                "acquisition_failure": 0.25,
                "activation_failure": 0.25,
                "monetization_failure": 0.25,
                "positioning_failure": 0.25
            }
            agent_state = AgentState(
                user_id=project.workspace.user_id,
                goal_id=project.growth_goal.id,
                agent_name="ProbabilisticAnalytics",
                state_json={"prior_probabilities": initial_priors}
            )
            db.add(agent_state)
            priors = initial_priors

        analysis = run_probabilistic_analysis(
            project_id=project_id,
            funnel_metrics=funnel_metrics,
            market_data={"demand_score": demand_score},
            prior_probabilities=priors
        )

        b_type = analysis["primary_bottleneck"].lower().replace(" failure", "").replace(" ", "_")
        if b_type not in ["acquisition", "messaging", "pricing", "pm_fit"]:
            # Map back to known types
            mapping = {
                "acquisition": "acquisition",
                "activation": "messaging",
                "monetization": "pricing",
                "positioning": "pm_fit"
            }
            b_type = mapping.get(b_type, "acquisition")

        severity = "moderate"
        if analysis["probability"] > 0.6: severity = "high"
        if analysis["probability"] > 0.8: severity = "critical"

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="Bottleneck_Detector", input_summary=f"Probabilistic Analysis: {analysis['reasoning_trace'][:100]}"))

        from app.models.db_models import FailureReport
        report = FailureReport(
            project_id=project_id,
            type=b_type,
            severity=severity,
            root_cause=analysis["reasoning_trace"],
            recommended_fix=analysis["recommended_action"],
            automation_suggestion={"target_agent": "Orchestrator", "highest_leverage": analysis["highest_leverage_variable"]}
        )
        db.add(report)
        
        db.add(AgentEventLog(
            project_id=project_id,
            agent_name="Orchestrator",
            event_type="BOTTLENECK_DETECTED",
            payload={
                "bottleneck_type": b_type,
                "severity": severity,
                "probability": analysis["probability"],
                "reasoning": analysis["reasoning_trace"]
            }
        ))
        await db.commit()

        return BottleneckOut(
            bottleneck_type=b_type,
            severity_level=severity,
            issue=analysis["reasoning_trace"],
            recommended_next_action=analysis["recommended_action"],
            metrics_analyzed={
                **funnel_metrics,
                "probability": analysis["probability"],
                "highest_leverage": analysis["highest_leverage_variable"]
            },
            timestamp=datetime.now()
        )

    @staticmethod
    async def generate_outreach_package(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 5: Structured Outreach Package."""
        stmt = select(Project).where(Project.id == project_id)
        res = await db.execute(stmt)
        project = res.scalar_one()

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="CommunicationAgent", input_summary="Drafting outreach package"))

        # Get primary ICP
        icp_stmt = select(ICP).where(ICP.project_id == project_id, ICP.is_primary == True)
        icp_res = await db.execute(icp_stmt)
        icp = icp_res.scalar_one_or_none()

        icp_context = f"Segment: {icp.segment_name}\nPain Points: {icp.primary_pain_points}" if icp else "General business segment"

        prompt = f"""Generate a structured outreach package for this project.
        
        PROJECT: {project.business_idea}
        CONTEXT: {icp_context}
        PRICING: {project.pricing}

        Return JSON:
        {{
            "email_sequence": [
                {{ "step": 1, "subject": "...", "body": "..." }},
                {{ "step": 2, "subject": "...", "body": "..." }}
            ],
            "social_dm_variant": "...",
            "subject_lines": ["...", "..."],
            "call_to_action_variants": ["...", "..."]
        }}
        """
        
        loop = asyncio.get_running_loop()
        package = await loop.run_in_executor(None, call_llm_json, prompt)
        event = AgentEventLog(
            project_id=project_id,
            agent_name="CommunicationAgent",
            event_type="OUTREACH_DRAFTED",
            payload={"steps": len(package.get("email_sequence", []))}
        )
        db.add(event)
        await db.commit()
        
        return package

    @staticmethod
    async def generate_content_plan(project_id: str, db: AsyncSession) -> ContentPlan:
        """Capability 8: Persistent 30-Day Content Strategy."""
        stmt = select(Project).where(Project.id == project_id)
        res = await db.execute(stmt)
        project = res.scalar_one()

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="ContentAgent", input_summary="Creating 30-day content strategy"))

        from app.agents.content_agent import plan_content
        loop = asyncio.get_running_loop()
        raw_plan = await loop.run_in_executor(
            None, 
            lambda: plan_content(
                idea=project.business_idea,
                target_market=project.target_audience or "general market",
                goals=["awareness", "leads", "sales"]
            )
        )

        plan = ContentPlan(
            project_id=project_id,
            blog_topics=raw_plan["blog_topics"],
            linkedin_posts=raw_plan["linkedin_posts"],
            twitter_threads=raw_plan["twitter_threads"],
            seo_keywords=raw_plan["seo_keywords"],
            weekly_calendar=raw_plan["weekly_calendar"]
        )
        db.add(plan)

        event = AgentEventLog(
            project_id=project_id,
            agent_name="ContentAgent",
            event_type="CONTENT_PLAN_GENERATED",
            payload={"keyword_count": len(raw_plan["seo_keywords"])}
        )
        db.add(event)
        await db.commit()
        return plan

    @staticmethod
    async def validate_market_persistent(project_id: str, db: AsyncSession) -> IdeaReport:
        """Capability 1: Persistent Market Intelligence analysis."""
        stmt = select(Project).where(Project.id == project_id)
        res = await db.execute(stmt)
        project = res.scalar_one()

        # Log Agent Run
        ws_stmt = select(Workspace.user_id).where(Workspace.id == project.workspace_id)
        ws_res = await db.execute(ws_stmt)
        user_id = ws_res.scalar_one_or_none()
        if user_id:
            db.add(AgentRun(user_id=user_id, project_id=project_id, agent_type="MarketAgent", input_summary="Full market intelligence analysis"))

        from app.agents.market_agent import validate_idea
        from app.models.schemas import IdeaValidationRequest

        # Run full synchronous pipeline in executor to avoid blocking
        request = IdeaValidationRequest(
            idea=project.business_idea,
            target_market=project.target_audience
        )
        loop = asyncio.get_event_loop()
        validation_res = await loop.run_in_executor(None, validate_idea, request)

        report = IdeaReport(
            user_id=user_id,
            project_id=project_id,
            idea=project.business_idea,
            target_market=project.target_audience,
            demand_score=validation_res.metrics.demand_score,
            metrics=validation_res.metrics.model_dump(),
            retrieved_insights=validation_res.retrieved_insights,
            competitor_analysis=[c.model_dump() for c in validation_res.competitor_analysis],
            strategy_report=validation_res.strategy_report,
            revenue_estimate=validation_res.revenue_potential.monthly_revenue_potential if validation_res.revenue_potential else None,
            saturation_index=validation_res.saturation.index if validation_res.saturation else None,
            confidence_score=validation_res.revenue_potential.confidence_score if validation_res.revenue_potential else None,
            seven_day_plan=validation_res.seven_day_plan
        )
        db.add(report)

        # Update cache on project
        project.cached_demand_score = validation_res.metrics.demand_score
        if validation_res.revenue_potential:
            project.cached_revenue_forecast = validation_res.revenue_potential.monthly_revenue_potential

        event = AgentEventLog(
            project_id=project_id,
            agent_name="MarketAgent",
            event_type="MARKET_ANALYSIS_COMPLETED",
            payload={"score": validation_res.metrics.demand_score}
        )
        db.add(event)
        
        # Determine if stage should move from IDEATION to VALIDATION
        if project.stage == "IDEATION" and validation_res.metrics.demand_score > 50:
            project.stage = "VALIDATION"
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="Orchestrator",
                event_type="STAGE_TRANSITION",
                payload={"from": "IDEATION", "to": "VALIDATION", "reason": "Market analysis completed with high score"}
            ))

        await db.commit()
        return report

    @staticmethod
    async def execute_outreach(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 10: Automated Outreach Execution using EmailService."""
        from app.services.email_service import EmailService
        from app.models.db_models import Campaign, EmailAccount, EmailLog
        
        # 1. Fetch context
        project = await db.get(Project, project_id)
        if not project: raise ValueError("Project not found")

        camp_stmt = select(Campaign).where(Campaign.project_id == project_id, Campaign.status == "active")
        camp_res = await db.execute(camp_stmt)
        campaigns = camp_res.scalars().all()

        acc_stmt = select(EmailAccount).where(EmailAccount.user_id == project.workspace.user_id, EmailAccount.active_status == True)
        acc_res = await db.execute(acc_stmt)
        account = acc_res.scalar_one_or_none()

        if not campaigns or not account:
            return {"status": "skipped", "reason": "Missing active campaign or email account"}

        sent_count = 0
        limit = 5 # Safety batch limit per orchestrator tick
        
        # 2. Get leads that haven't been contacted
        lead_stmt = select(Lead).where(
            Lead.project_id == project_id, 
            Lead.status == "NEW",
            Lead.emails_sent == 0
        ).limit(limit)
        lead_res = await db.execute(lead_stmt)
        leads = lead_res.scalars().all()

        for lead in leads:
            campaign = campaigns[0]
            if not campaign.steps or len(campaign.steps) == 0: continue
            
            step = campaign.steps[0]
            success = await EmailService.send_email(
                db, 
                account.id, 
                lead.email, 
                step.get("subject", "Connecting"), 
                step.get("body", ""), 
                lead_id=lead.id,
                campaign_id=campaign.id
            )
            if success:
                sent_count += 1

        if sent_count > 0:
            if project.stage == "LEADS_CAPTURED":
                project.stage = "OUTREACH_ACTIVE"
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="CommunicationAgent",
                event_type="OUTREACH_BATCH_SENT",
                payload={"count": sent_count}
            ))
            await db.commit()

        return {"status": "success", "sent_count": sent_count}

    @staticmethod
    async def auto_score_leads(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 11: Automated Lead Scoring & Segmentation."""
        stmt = select(Lead).where(Lead.project_id == project_id)
        res = await db.execute(stmt)
        leads = res.scalars().all()

        updated = 0
        for lead in leads:
            # Scoring logic
            score = lead.interest_score
            if lead.replies_received > 0: score += 50
            if lead.emails_sent > 1: score += 10
            
            lead.interest_score = min(score, 100)
            
            # Segmentation logic
            if lead.interest_score > 80: lead.segment = "HOT"
            elif lead.interest_score > 50: lead.segment = "WARM"
            else: lead.segment = "COLD"
            
            updated += 1

        await db.commit()
        return {"updated_count": updated}

    @staticmethod
    async def optimize_landing_page_auto(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 12: Landing Page Headline Optimization."""
        lp_stmt = select(LandingPage).where(LandingPage.project_id == project_id).order_by(desc(LandingPage.version))
        lp_res = await db.execute(lp_stmt)
        latest_lp = lp_res.scalar_one_or_none()
        
        if not latest_lp: return {"status": "skipped", "reason": "No landing page found"}
        
        # Mocking low conversion check (real would query LandingLead metrics)
        needs_opt = True 
        
        if needs_opt:
            prompt = f"Given this headline: '{latest_lp.hero_section['headline']}', generate a higher-converting variant for {latest_lp.project_id}."
            new_headline = "New AI Optimized Headline" # Real LLM call here
            
            new_lp = LandingPage(
                project_id=project_id,
                version=latest_lp.version + 1,
                hero_section={**latest_lp.hero_section, "headline": new_headline},
                problem_section=latest_lp.problem_section,
                solution_section=latest_lp.solution_section,
                feature_list=latest_lp.feature_list,
                pricing_section=latest_lp.pricing_section,
                testimonials=latest_lp.testimonials,
                faq_section=latest_lp.faq_section,
                call_to_action=latest_lp.call_to_action
            )
            db.add(new_lp)
            
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="LP_Optimizer",
                event_type="LP_OPTIMIZED",
                payload={"old_headline": latest_lp.hero_section['headline'], "new_headline": new_headline}
            ))
            
            await db.commit()
            return {"status": "optimized", "new_version": new_lp.version}
        
        return {"status": "skipped", "reason": "Conversion rate within threshold"}

    @staticmethod
    async def auto_update_forecast(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 13: Revenue Forecast Auto-Update & Gap Analysis."""
        forecast = await LifecycleEngine.run_forecasting(project_id, db)
        
        project_stmt = select(Project).where(Project.id == project_id)
        res = await db.execute(project_stmt)
        project = res.scalar_one()
        
        revenue_goal = project.revenue_goal or 5000.0
        gap = revenue_goal - forecast.projected_monthly_revenue
        
        if gap > (revenue_goal * 0.2): # If gap > 20%
            # Trigger optimization suggestion via task queue
            from app.agents.growth_orchestrator import GrowthOrchestrator
            await GrowthOrchestrator.create_task(
                db, project_id, "detect_bottleneck", {}, priority=4
            )
            
            db.add(AgentEventLog(
                project_id=project_id,
                agent_name="Orchestrator",
                event_type="REVENUE_GAP_DETECTED",
                payload={"gap": gap, "threshold": revenue_goal * 0.2}
            ))
            
        await db.commit()
        return {"forecast": forecast.projected_monthly_revenue, "gap": gap}

    @staticmethod
    async def get_project_dashboard_stats(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 14: Centralized Dashboard Metrics Provider."""
        project = await db.get(Project, project_id)
        if not project: raise ValueError("Project not found")

        # Lead count
        l_res = await db.execute(select(func.count(Lead.id)).where(Lead.project_id == project_id))
        lead_count = l_res.scalar() or 0

        # Conv rate
        converted_res = await db.execute(select(func.count(Lead.id)).where(Lead.project_id == project_id, Lead.status == "CONVERTED"))
        converted_count = converted_res.scalar() or 0
        conv_rate = (converted_count / lead_count * 100) if lead_count > 0 else 0

        # Active campaigns
        camp_res = await db.execute(select(func.count(Campaign.id)).where(Campaign.project_id == project_id, Campaign.status == "active"))
        active_campaigns = camp_res.scalar() or 0

        # Bottleneck
        event_stmt = select(AgentEventLog).where(
            AgentEventLog.project_id == project_id, 
            AgentEventLog.event_type == "BOTTLENECK_DETECTED"
        ).order_by(desc(AgentEventLog.created_at)).limit(1)
        event_res = await db.execute(event_stmt)
        latest_bottleneck = event_res.scalar_one_or_none()

        # Forecast
        f_stmt = select(ForecastHistory).where(ForecastHistory.project_id == project_id).order_by(desc(ForecastHistory.created_at)).limit(1)
        f_res = await db.execute(f_stmt)
        latest_forecast = f_res.scalar_one_or_none()

        # Failure Reports
        fail_stmt = select(FailureReport).where(FailureReport.project_id == project_id).order_by(desc(FailureReport.created_at)).limit(1)
        fail_res = await db.execute(fail_stmt)
        latest_failure = fail_res.scalar_one_or_none()

        # v0.6 Funnel Logic
        # 1. Impressions (Simulated based on demand if no real tracking yet)
        potential_res = await db.execute(select(IdeaReport).where(IdeaReport.project_id == project_id).order_by(desc(IdeaReport.created_at)).limit(1))
        latest_report = potential_res.scalar_one_or_none()
        base_traffic = (latest_report.demand_score * 10) if latest_report else 100
        impressions = base_traffic + (lead_count * 5)
        
        # 2. Contacted
        contacted_res = await db.execute(select(func.count(Lead.id)).where(Lead.project_id == project_id, Lead.status != "NEW"))
        contacted_count = contacted_res.scalar() or 0

        # --- NEW: Probabilistic Analytics Injection ---
        from app.agents.probabilistic_analytics_agent import run_probabilistic_analysis
        import math
        
        # Fetch priors
        priors = None
        if project.growth_goal:
            state_stmt = select(AgentState).where(
                AgentState.goal_id == project.growth_goal.id,
                AgentState.agent_name == "ProbabilisticAnalytics"
            )
            state_res = await db.execute(state_stmt)
            agent_state = state_res.scalar_one_or_none()
            if agent_state:
                priors = agent_state.state_json.get("prior_probabilities")

        # Prep metrics
        avg_price = 49.0
        if project.pricing:
            import re
            match = re.search(r'\$?(\d+)', project.pricing)
            if match: avg_price = float(match.group(1))

        funnel_metrics = {
            "traffic": int(impressions),
            "leads": lead_count,
            "conversion_rate": (converted_count / lead_count) if lead_count > 0 else 0,
            "avg_price": avg_price,
            "revenue": converted_count * avg_price
        }

        analysis = run_probabilistic_analysis(
            project_id=project_id,
            funnel_metrics=funnel_metrics,
            market_data={"demand_score": project.cached_demand_score},
            prior_probabilities=priors
        )

        # Generate Histogram Samples for Monte Carlo visual
        mu = analysis["expected_revenue"]
        samples = []
        for i in range(40):
            val = mu * (0.5 + (i/20.0))
            # Normal distribution-ish count
            cnt = int(100 * math.exp(-math.pow(i - 15, 2) / 50))
            samples.append({"bin": f"${int(val/1000)}k", "count": cnt, "value": val})

        return {
            "stage": project.stage,
            "demand_score": project.cached_demand_score or 0,
            "lead_count": lead_count,
            "conversion_rate": round(conv_rate, 2),
            "revenue_forecast": analysis["expected_revenue"],
            "probability_to_goal": analysis["growth_probability_30d"],
            "risk_score": analysis["confidence_level"].upper(),
            "bottleneck_type": analysis["primary_bottleneck"].lower(),
            "active_campaigns": active_campaigns,
            "automation_status": project.automation_level,
            "highest_leverage_variable": analysis["highest_leverage_variable"],
            "z_scores": analysis["z_scores"],
            "elasticity": analysis["elasticity"],
            "reasoning": analysis["reasoning_trace"],
            "revenue_distribution": {
                "samples": samples,
                "p25": analysis["revenue_range"]["low"],
                "p50": analysis["expected_revenue"],
                "p75": analysis["expected_revenue"] * 1.25,
                "p95": analysis["revenue_range"]["high"]
            },
            "bottleneck_probabilities": {
                "acquisition": analysis["bottleneck_probabilities"].get("acquisition_failure", 0.25),
                "activation": analysis["bottleneck_probabilities"].get("activation_failure", 0.25),
                "monetization": analysis["bottleneck_probabilities"].get("monetization_failure", 0.25),
                "positioning": analysis["bottleneck_probabilities"].get("positioning_failure", 0.25)
            },
            "funnel": {
                "impressions": int(impressions),
                "leads": lead_count,
                "contacted": contacted_count,
                "converted": converted_count,
                "values": [int(impressions), lead_count, contacted_count, converted_count],
                "labels": ["Awareness", "Leads", "Contacted", "Converted"]
            },
            "integrations": {
                "whatsapp": "awaiting_keys", # Logic for WhatsApp specific check if needed
                "instagram": "connected" if (await db.execute(select(SocialAccount).where(SocialAccount.user_id == project.workspace.user_id, SocialAccount.platform == 'instagram'))).scalar_one_or_none() else "awaiting_keys",
                "twitter": "connected" if (await db.execute(select(SocialAccount).where(SocialAccount.user_id == project.workspace.user_id, SocialAccount.platform == 'twitter'))).scalar_one_or_none() else "awaiting_keys",
                "email": "connected" if (await db.execute(select(EmailAccount).where(EmailAccount.user_id == project.workspace.user_id, EmailAccount.active_status == True))).scalar_one_or_none() else "awaiting_keys",
                "youtube": "awaiting_keys"
            },
            "failure_alert": {
                "type": latest_failure.type,
                "severity": latest_failure.severity,
                "fix": latest_failure.recommended_fix
            } if latest_failure else None
        }

    @staticmethod
    async def update_bayesian_beliefs(project_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Capability 15: Weekly Bayesian Belief Updating."""
        project = await db.get(Project, project_id)
        if not project or not project.growth_goal: 
            return {"status": "skipped", "reason": "No goal or project"}

        # 1. Fetch current priors from AgentState
        state_stmt = select(AgentState).where(
            AgentState.goal_id == project.growth_goal.id,
            AgentState.agent_name == "ProbabilisticAnalytics"
        )
        state_res = await db.execute(state_stmt)
        agent_state = state_res.scalar_one_or_none()
        if not agent_state:
            # Initialize if missing
            initial_priors = {
                "acquisition_failure": 0.25,
                "activation_failure": 0.25,
                "monetization_failure": 0.25,
                "positioning_failure": 0.25
            }
            agent_state = AgentState(
                user_id=project.workspace.user_id,
                goal_id=project.growth_goal.id,
                agent_name="ProbabilisticAnalytics",
                state_json={"prior_probabilities": initial_priors}
            )
            db.add(agent_state)
            await db.flush()

        priors = agent_state.state_json.get("prior_probabilities", {
            "acquisition_failure": 0.25,
            "activation_failure": 0.25,
            "monetization_failure": 0.25,
            "positioning_failure": 0.25
        })

        # 2. Compare Weekly Revenue Delta
        avg_price = 49.0
        if project.pricing:
            import re
            match = re.search(r'\$?(\d+)', project.pricing)
            if match: avg_price = float(match.group(1))

        # Leads converted in last 7 days
        from datetime import timedelta
        now = datetime.now()
        last_week = now - timedelta(days=7)
        two_weeks = now - timedelta(days=14)

        current_res = await db.execute(select(func.count(Lead.id)).where(
            Lead.project_id == project_id, Lead.status == "CONVERTED", Lead.created_at >= last_week
        ))
        curr_leads = current_res.scalar() or 0
        
        prev_res = await db.execute(select(func.count(Lead.id)).where(
            Lead.project_id == project_id, Lead.status == "CONVERTED", 
            Lead.created_at >= two_weeks, Lead.created_at < last_week
        ))
        prev_leads = prev_res.scalar() or 0

        curr_rev = curr_leads * avg_price
        prev_rev = prev_leads * avg_price
        delta = curr_rev - prev_rev

        # 3. Update Beliefs (Heuristic Bayesian Update)
        # If revenue is flat or down, increase failure priors
        if delta <= 0:
            # Look at what we *thought* was the problem
            from sqlalchemy import desc
            last_fail_stmt = select(FailureReport).where(FailureReport.project_id == project_id).order_by(desc(FailureReport.created_at)).limit(1)
            f_res = await db.execute(last_fail_stmt)
            last_fail = f_res.scalar_one_or_none()
            
            if last_fail:
                b_key = last_fail.type.lower().replace(" messaging", "_failure").replace("pricing", "monetization").replace("pm_fit", "positioning").strip()
                if not b_key.endswith("_failure"): b_key += "_failure"
                if b_key in priors:
                    priors[b_key] *= 1.2 # Strengthen belief in this failure type as it persists
        else:
            # Revenue is up! Slightly normalize towards uniform (uncertainty) or keep as is.
            for k in priors:
                priors[k] = (priors[k] + 0.25) / 2.0

        # Normalize
        total = sum(priors.values())
        if total > 0:
            for k in priors:
                priors[k] /= total
                priors[k] = round(priors[k], 4)

        # 4. Save and Log
        agent_state.state_json = {"prior_probabilities": priors}
        db.add(AgentEventLog(
            project_id=project_id,
            agent_name="AnalyticsAgent",
            event_type="BELIEFS_UPDATED",
            payload={"new_priors": priors, "revenue_delta": delta}
        ))
        
        await db.commit()
        logger.info("[Bayesian Update] Project %s priors updated. Revenue Delta: $%.2f", project_id, delta)
        
        return {"status": "updated", "new_priors": priors, "delta": delta}

