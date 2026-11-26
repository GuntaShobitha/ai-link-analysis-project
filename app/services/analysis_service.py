from app.services.llm_service import generate_analysis_json
from app.services.competitor_service import competitor_research_note

def analyze_website(website: dict) -> dict:
    prompt = f"""
You are a careful website business, SEO, and audience analyst.
Analyze ONLY the website evidence below. Return valid JSON only, with exactly the keys
and shape shown in the schema. Do not wrap JSON in markdown.

Rules:
- Ground brand, products and services in the supplied page content.
- Clearly label inferred services/audiences as inferred.
- Competitor suggestions are hypotheses only, not verified research. Include up to 3
  relevant competitor examples only if you can name plausible real companies confidently;
  otherwise return an empty competitors array and explain research is needed.
- Never invent search volumes, rankings, traffic, or measured performance.
- Search query recommendations may be suitable for Google, Facebook, Instagram,
  LinkedIn, and X. Include query, platforms, intent, business_relevance, target_audience.
- Provide exactly 5 search query recommendations and up to 5 services.
- Use concise, practical recommendations. If a field cannot be established, say
  "Not identified from the supplied page" rather than inventing it.
- Include a "evidence_basis" or "confidence" note where helpful.

JSON schema:
{{
  "brand": {{
    "name": "string",
    "category": "string",
    "summary": "string"
  }},
  "analysis": {{
    "competitor_analysis": {{
      "brand_overview": "string",
      "competitors": [
        {{
          "name": "string",
          "overview": "string",
          "strengths": ["string"],
          "weaknesses_or_gaps": ["string"],
          "research_status": "AI-generated suggestion; verify independently"
        }}
      ],
      "strengths": ["string"],
      "opportunities": ["string"],
      "research_note": "string"
    }},
    "target_search_queries": [
      {{
        "query": "string",
        "platforms": ["Google"],
        "intent": "string",
        "business_relevance": "string",
        "target_audience": "string"
      }}
    ],
    "seo_improvements": {{
      "primary_keyword": "string",
      "secondary_keywords": ["string"],
      "long_tail_keywords": ["string"],
      "recommended_title": "string",
      "meta_description": "string",
      "supporting_content": ["string"]
    }},
    "top_services": [
      {{
        "service_name": "string",
        "description": "string",
        "target_industry": "string",
        "target_customer": "string",
        "main_benefit": "string",
        "source_type": "identified from page or inferred recommendation"
      }}
    ],
    "target_audience": {{
      "primary_audience": ["string"],
      "secondary_audience": ["string"],
      "industries": ["string"],
      "business_types": ["string"],
      "customer_profiles": ["string"],
      "geographical_focus": "string",
      "customer_needs": ["string"],
      "potential_interests": ["string"],
      "recommended_marketing_segments": ["string"]
    }}
  }}
}}

Competitor caution: {competitor_research_note()}

WEBSITE EVIDENCE:
URL: {website['url']}
Page title: {website['title']}
Meta description: {website['meta_description']}
H1 headings: {website['h1']}
Other headings: {website['headings']}
Extracted page text:
{website['text']}
"""
    data = generate_analysis_json(prompt)
    if not isinstance(data, dict) or "brand" not in data or "analysis" not in data:
        raise RuntimeError("Gemini response did not contain the required brand and analysis objects.")
    return data
