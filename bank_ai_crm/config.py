from __future__ import annotations

from datetime import date


HACKATHON_TODAY = date(2026, 6, 27)
PROMPT_VERSION = "crm_copilot_v1"
SCHEMA_VERSION = "1.0"

ALLOWED_ENDPOINTS = {
    "GET /customers",
    "GET /opportunities",
    "GET /interactions",
    "GET /campaigns",
    "GET /products",
    "POST /draft-email",
    "POST /call-script",
}

ALLOWED_MCP_TOOLS = {
    "crm.customers.search",
    "crm.customers.get360",
    "crm.deposits.maturing",
    "crm.opportunities.list",
    "crm.interactions.list",
    "crm.campaigns.match",
    "crm.products.search",
    "crm.drafts.email",
    "crm.drafts.call_script",
}
