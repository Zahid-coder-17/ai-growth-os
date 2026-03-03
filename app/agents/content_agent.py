"""
content_agent.py
----------------
Generates a full 30-day content strategy including blog topics, LinkedIn posts,
Twitter threads, SEO keywords, and a weekly content calendar.
"""

import logging

from app.agents.base_agent import call_llm_json

logger = logging.getLogger(__name__)

SYSTEM = (
    "You are a senior content strategist and SEO specialist. "
    "You create data-informed content plans that drive organic traffic and leads. "
    "Always respond with valid JSON only. No markdown, no extra text."
)


def plan_content(idea: str, target_market: str, goals: list[str]) -> dict:
    """
    Create a comprehensive content strategy.

    Returns a dict with keys:
      blog_topics, linkedin_posts, twitter_threads, seo_keywords, weekly_calendar
    """
    goals_str = ", ".join(goals) if goals else "brand awareness and lead generation"

    prompt = f"""Create a 30-day content strategy for this business:

BUSINESS IDEA: {idea}
TARGET MARKET: {target_market}
MARKETING GOALS: {goals_str}

Return a JSON object with EXACTLY these keys:

{{
  "blog_topics": [
    {{"title": "Blog post title", "keyword": "primary SEO keyword", "outline": ["Section 1", "Section 2", "Section 3", "Section 4"]}},
    {{"title": "Blog post title 2", "keyword": "primary keyword 2", "outline": ["Section 1", "Section 2", "Section 3"]}},
    {{"title": "Blog post title 3", "keyword": "primary keyword 3", "outline": ["Section 1", "Section 2", "Section 3"]}},
    {{"title": "Blog post title 4", "keyword": "primary keyword 4", "outline": ["Section 1", "Section 2", "Section 3"]}},
    {{"title": "Blog post title 5", "keyword": "primary keyword 5", "outline": ["Section 1", "Section 2", "Section 3"]}}
  ],
  "linkedin_posts": [
    "LinkedIn post hook 1 — controversial or insightful opening statement (1-2 lines)",
    "LinkedIn post hook 2 — personal story or lesson",
    "LinkedIn post hook 3 — industry insight or data point",
    "LinkedIn post hook 4 — how-to or tip",
    "LinkedIn post hook 5 — question or poll idea"
  ],
  "twitter_threads": [
    {{
      "title": "Thread topic 1",
      "hook": "Tweet 1: the hook that makes people click 'show more'",
      "points": ["Tweet 2: point 1", "Tweet 3: point 2", "Tweet 4: point 3", "Tweet 5: call to action"]
    }},
    {{
      "title": "Thread topic 2",
      "hook": "Tweet 1: compelling open",
      "points": ["Tweet 2: insight", "Tweet 3: insight", "Tweet 4: insight", "Tweet 5: cta"]
    }},
    {{
      "title": "Thread topic 3",
      "hook": "Tweet 1: compelling open",
      "points": ["Tweet 2: insight", "Tweet 3: insight", "Tweet 4: insight", "Tweet 5: cta"]
    }}
  ],
  "seo_keywords": [
    "keyword 1", "keyword 2", "keyword 3", "keyword 4", "keyword 5",
    "keyword 6", "keyword 7", "keyword 8", "keyword 9", "keyword 10",
    "long-tail keyword 11", "long-tail keyword 12"
  ],
  "weekly_calendar": "Week 1: Mon-Blog draft, Wed-LinkedIn post, Fri-Twitter thread | Week 2: Mon-Blog publish+SEO, Wed-LinkedIn engagement, Fri-Thread 2 | Week 3: Guest post outreach, LinkedIn video, Infographic | Week 4: Case study, LinkedIn poll, Thread 3 + newsletter"
}}"""

    logger.info("Content agent running for idea: %.60s…", idea)
    result = call_llm_json(prompt, system=SYSTEM)
    logger.info("Content agent complete — keys: %s", list(result.keys()))
    return result
