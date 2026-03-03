"""
communication_agent.py
-----------------------
v0.4: From copywriter → conversion optimizer.

New capabilities:
  - Template performance awareness (prefer top-scoring style)
  - Multi-step campaign generation (3-step sequence)
  - Objection classification + tailored responses
  - Email template structure for DB persistence
"""

import logging
from typing import Optional

from app.agents.base_agent import call_llm_json

logger = logging.getLogger(__name__)

SYSTEM = (
    "You are an expert copywriter and growth marketer. "
    "You write conversion-focused, human outreach messages. "
    "Always respond with valid JSON only. No markdown, no extra text."
)

OBJECTION_SYSTEM = (
    "You are a sales objection handling specialist. "
    "Always respond with valid JSON only. No markdown, no extra text."
)

CAMPAIGN_SYSTEM = (
    "You are a conversion-focused email campaign strategist. "
    "Always respond with valid JSON only. No markdown, no extra text."
)

CHANNEL_GUIDANCE = {
    "email": "Professional cold email with subject line. 3-4 short paragraphs max.",
    "linkedin": "LinkedIn connection request + follow-up InMail. Warm, professional.",
    "twitter": "Twitter/X DM. Casual, concise, under 280 chars per message.",
    "cold_dm": "Generic DM (chat app / forum). Conversational and genuine.",
    "product_hunt": "Product Hunt launch comment / upvote request. Enthusiastic, community-focused.",
}

TONE_GUIDANCE = {
    "professional": "Formal, business-appropriate, data-driven.",
    "casual": "Friendly and relaxed, like talking to a peer.",
    "friendly": "Warm, helpful, empathetic.",
    "urgent": "Creates FOMO with a time-sensitive hook without being spammy.",
}

OBJECTION_PATTERNS = {
    "price": ["too expensive", "can't afford", "too costly", "out of budget", "overpriced"],
    "timing": ["not now", "bad timing", "maybe later", "not ready", "next quarter"],
    "budget": ["no budget", "budget freeze", "budget cut", "no funds", "limited budget"],
    "trust": ["not sure", "need to think", "let me check", "need approval"],
    "competitor": ["already use", "using another", "have a solution"],
}


def classify_objection_locally(reply_text: str) -> Optional[str]:
    """
    Quick local pattern match to pre-classify objection before LLM call.
    Returns objection type or None.
    """
    reply_lower = reply_text.lower()
    for obj_type, patterns in OBJECTION_PATTERNS.items():
        if any(p in reply_lower for p in patterns):
            return obj_type
    return None


def draft_outreach(
    idea: str,
    target_audience: str,
    channel: str,
    tone: str,
    pain_point: str = "",
    top_template_style: str = "",
) -> dict:
    """
    Generate full outreach copy for the specified channel and tone.
    If top_template_style is provided, bias the LLM toward that style.

    Returns a dict with keys:
      subject, hook, body, cta, follow_up, social_post
    """
    channel_note = CHANNEL_GUIDANCE.get(channel, "Direct message.")
    tone_note = TONE_GUIDANCE.get(tone, "Professional.")
    pain_str = f"\nKEY PAIN POINT TO ADDRESS: {pain_point}" if pain_point.strip() else ""
    style_str = (
        f"\nPERFORMANCE NOTE: Our best-performing templates use this style — {top_template_style}. "
        "Adopt similar phrasing and structure."
    ) if top_template_style else ""

    prompt = f"""Write outreach copy for this business:

BUSINESS IDEA: {idea}
TARGET AUDIENCE: {target_audience}
CHANNEL: {channel} — {channel_note}
TONE: {tone} — {tone_note}{pain_str}{style_str}

Return a JSON object with EXACTLY these keys:

{{
  "subject": "Email subject line or LinkedIn message title (compelling, 6-10 words)",
  "hook": "Opening sentence that grabs attention immediately (1 sentence)",
  "body": "Full message body — 3 short paragraphs. Start with empathy, introduce value, build credibility.",
  "cta": "One clear call-to-action (e.g. 'Book a 15-min call?' or 'Would you try it free?')",
  "follow_up": "Follow-up message to send 5-7 days later if no reply (2-3 sentences)",
  "social_post": "Public Twitter/LinkedIn post announcing this product (2-3 sentences, include relevant hashtags)"
}}"""

    logger.info("Communication agent: channel=%s tone=%s idea=%.50s…", channel, tone, idea)
    result = call_llm_json(prompt, system=SYSTEM)
    logger.info("Communication agent complete — keys: %s", list(result.keys()))
    return result


def generate_campaign_steps(
    idea: str,
    target_audience: str,
    channel: str = "email",
    tone: str = "professional",
) -> dict:
    """
    Generate a 3-step campaign sequence:
      Step 1: Initial outreach
      Step 2: Follow-up (3 days later)
      Step 3: Final reminder (7 days later)

    Returns dict with steps list.
    """
    channel_note = CHANNEL_GUIDANCE.get(channel, "Direct message.")
    tone_note = TONE_GUIDANCE.get(tone, "Professional.")

    prompt = f"""Create a 3-step email campaign sequence for this business:

BUSINESS IDEA: {idea}
TARGET AUDIENCE: {target_audience}
CHANNEL: {channel} — {channel_note}
TONE: {tone} — {tone_note}

Return a JSON object:
{{
  "steps": [
    {{
      "step": 1,
      "days_offset": 0,
      "subject": "Initial email subject line",
      "body": "Initial outreach email body — 3 short paragraphs. Empathy → value → credibility.",
      "cta": "Specific call to action"
    }},
    {{
      "step": 2,
      "days_offset": 3,
      "subject": "Follow-up subject line (reference step 1 subtly)",
      "body": "Follow-up email body — 2 paragraphs. New angle, add social proof or case study.",
      "cta": "Lower friction CTA — e.g. 'Worth a 10-min chat?'"
    }},
    {{
      "step": 3,
      "days_offset": 7,
      "subject": "Final reminder subject line",
      "body": "Final reminder — 1-2 paragraphs. Create urgency. Offer to close the loop.",
      "cta": "Last chance CTA — e.g. 'Shall I close this out?'"
    }}
  ]
}}"""

    logger.info("Campaign generation: idea=%.50s…", idea)
    result = call_llm_json(prompt, system=CAMPAIGN_SYSTEM)
    logger.info("Campaign generation complete.")
    return result


def classify_objection_and_respond(
    reply_text: str,
    idea: str,
    target_audience: str,
) -> dict:
    """
    Classify an objection in a reply and generate a tailored response.

    Returns dict with:
      objection_type: price | timing | budget | trust | competitor | unknown
      tailored_response: personalized reply to the objection
    """
    # Quick local classification first
    local_type = classify_objection_locally(reply_text)

    prompt = f"""A prospect replied to a sales email with an objection. Classify and respond.

PRODUCT IDEA: {idea}
TARGET AUDIENCE: {target_audience}
PROSPECT REPLY: "{reply_text}"

Return a JSON object:
{{
  "objection_type": "price" | "timing" | "budget" | "trust" | "competitor" | "unknown",
  "tailored_response": "A 2-3 sentence empathetic response that addresses the specific objection, reframes the value proposition, and suggests a low-friction next step."
}}

Objection type hint: {local_type or 'unknown — classify based on the reply text.'}"""

    logger.info("Objection classification for reply: %.60s…", reply_text)
    try:
        result = call_llm_json(prompt, system=OBJECTION_SYSTEM)
        return result
    except Exception as exc:
        logger.warning("Objection classification failed: %s", exc)
        return {
            "objection_type": local_type or "unknown",
            "tailored_response": (
                "I completely understand your concern. "
                "Would you be open to a quick 10-minute call where I can address this directly and show you exactly how we solve it?"
            ),
        }
