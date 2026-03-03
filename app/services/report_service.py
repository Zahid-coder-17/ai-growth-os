import logging
import io
import datetime
from typing import Dict, Any

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.db_models import Project, IdeaReport, ICP, ForecastHistory

logger = logging.getLogger(__name__)

class ReportService:
    """Generates premium Growth Strategy PDF reports."""

    @staticmethod
    async def generate_growth_strategy_pdf(project_id: str, db: AsyncSession) -> io.BytesIO:
        """
        Produce a high-fidelity PDF document containing:
        - Market Intelligence Summary
        - Funnel Metrics
        - ICP segments
        - 7-Day Action Roadmap
        """
        # 1. Fetch data
        project = await db.get(Project, project_id)
        if not project:
            raise ValueError("Project not found")

        report_stmt = select(IdeaReport).where(IdeaReport.project_id == project_id).order_by(IdeaReport.created_at.desc())
        report_res = await db.execute(report_stmt)
        latest_report = report_res.scalar_one_or_none()

        icps_stmt = select(ICP).where(ICP.project_id == project_id)
        icps_res = await db.execute(icps_stmt)
        all_icps = icps_res.scalars().all()

        from app.services.lifecycle_engine import LifecycleEngine
        stats = await LifecycleEngine.get_project_dashboard_stats(project_id, db)

        # 2. PDF Boilerplate
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=50, bottomMargin=50)
        styles = getSampleStyleSheet()
        
        # Custom premium styles
        styles.add(ParagraphStyle(
            name='PremiumTitle',
            fontSize=32,
            leading=38,
            textColor=colors.HexColor('#6366f1'), # Indigo-500
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            spaceAfter=15
        ))
        
        styles.add(ParagraphStyle(
            name='PremiumSectionHead',
            fontSize=16,
            leading=20,
            textColor=colors.HexColor('#111827'),
            fontName='Helvetica-Bold',
            spaceBefore=25,
            spaceAfter=12,
            borderPadding=8
        ))

        styles.add(ParagraphStyle(
            name='MetricLabel',
            fontSize=9,
            textColor=colors.HexColor('#6b7280'),
            fontName='Helvetica-Bold',
            alignment=TA_CENTER
        ))
        
        styles.add(ParagraphStyle(
            name='MetricValue',
            fontSize=22,
            textColor=colors.HexColor('#4f46e5'),
            fontName='Helvetica-Bold',
            alignment=TA_CENTER
        ))

        elements = []

        # --- COVER PAGE ---
        elements.append(Spacer(1, 120))
        elements.append(Paragraph("AI GROWTH STRATEGY", styles['PremiumTitle']))
        elements.append(Paragraph(f"{project.name}", styles['h1']))
        elements.append(Spacer(1, 20))
        elements.append(Paragraph(f"Analysis generated on {datetime.datetime.now().strftime('%Y-%m-%d')}", styles['Italic']))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("A strategic blueprint produced by the AI Growth OS Growth Engine.", styles['BodyText']))
        elements.append(Spacer(1, 250))
        elements.append(Paragraph("CONFIDENTIAL | FOR PROJECT OWNER ONLY", styles['MetricLabel']))
        elements.append(PageBreak())

        # --- MARKET INTELLIGENCE ---
        elements.append(Paragraph("MARKET INTELLIGENCE", styles['PremiumSectionHead']))
        elements.append(Paragraph(project.business_idea, styles['BodyText']))
        elements.append(Spacer(1, 20))

        # Metrics Hero Row
        data = [
            [Paragraph("Market Demand Score", styles['MetricLabel']), Paragraph("Revenue Potential", styles['MetricLabel'])],
            [Paragraph(f"{stats.get('demand_score', 0)}/100", styles['MetricValue']), Paragraph(f"${stats.get('revenue_forecast', 0):,.0f}", styles['MetricValue'])]
        ]
        t = Table(data, colWidths=[200, 200])
        t.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 30))

        if latest_report:
            elements.append(Paragraph("Retrieved Market Insights", styles['h3']))
            for insight in latest_report.retrieved_insights[:5]:
                elements.append(Paragraph(f"• {insight}", styles['BodyText']))
            elements.append(Spacer(1, 15))

        # --- CONVERSION FUNNEL ---
        elements.append(Paragraph("EXECUTIVE FUNNEL STATUS", styles['PremiumSectionHead']))
        funnel_data = stats.get('funnel', {})
        if funnel_data:
            f_vals = funnel_data.get('values', [])
            f_lbls = funnel_data.get('labels', [])
            
            table_data = [["Stage", "Volume", "Conversion Yield"]]
            for i in range(len(f_lbls)):
                vol = f_vals[i]
                yield_pct = "100%"
                if i > 0 and f_vals[i-1] > 0:
                    yield_pct = f"{(vol / f_vals[i-1] * 100):.1f}%"
                
                table_data.append([f_lbls[i], f"{vol:,}", yield_pct])
            
            ft = Table(table_data, colWidths=[150, 100, 150])
            ft.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f9fafb')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
                ('PADDING', (0, 0), (-1, -1), 10)
            ]))
            elements.append(ft)
        
        elements.append(PageBreak())

        # --- IDEAL CUSTOMER SEGMENTS ---
        elements.append(Paragraph("TARGET PERSONAS", styles['PremiumSectionHead']))
        for icp in all_icps:
            color = "#f5f3ff" if icp.is_primary else "#ffffff"
            elements.append(Paragraph(f"Segment: {icp.segment_name} {'(Primary)' if icp.is_primary else ''}", styles['h3']))
            elements.append(Paragraph(f"<b>Pain Points:</b> {', '.join(icp.primary_pain_points)}", styles['BodyText']))
            elements.append(Paragraph(f"<b>Channels:</b> {', '.join(icp.acquisition_channels)}", styles['BodyText']))
            elements.append(Spacer(1, 10))
        
        # --- 7-DAY ACTION PLAN ---
        elements.append(Spacer(1, 20))
        elements.append(Paragraph("7-DAY GROWTH ROADMAP", styles['PremiumSectionHead']))
        if latest_report and latest_report.seven_day_plan:
            plan_lines = latest_report.seven_day_plan
            for line in plan_lines:
                elements.append(Paragraph(line, styles['BodyText']))
                elements.append(Spacer(1, 5))
        else:
             elements.append(Paragraph("1. Validate Core Messaging", styles['BodyText']))
             elements.append(Paragraph("2. Deploy Landing Page", styles['BodyText']))
             elements.append(Paragraph("3. Launch Sourcing Scraper", styles['BodyText']))
             elements.append(Paragraph("4. Prime Email Campaign", styles['BodyText']))
             elements.append(Paragraph("5. Analyze Conversion Thresholds", styles['BodyText']))

        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer
