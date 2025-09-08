from __future__ import annotations
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from langchain_core.tools import tool
import math, os, glob

# ---------- Tool 1: Arps Decline Curve Forecast ----------
class DeclineInputs(BaseModel):
    qi: float = Field(..., description="Initial production rate (e.g., barrels/day)")
    Di: float = Field(..., description="Initial nominal decline (fraction, e.g., 0.6 for 60%)")
    b: float = Field(..., description="Arps b-factor (0 for exponential, typical 0<b<1 for hyperbolic)")
    months: int = Field(..., description="Number of months to forecast", ge=1, le=240)

@tool("decline_curve_forecast", args_schema=DeclineInputs, return_direct=False)
def decline_curve_forecast(qi: float, Di: float, b: float, months: int) -> Dict[str, Any]:
    """Run a simple Arps decline-curve forecast and return monthly rates and cumulative."""
    rates = []
    cum = 0.0
    for m in range(1, months + 1):
        t = m / 12.0  # years
        if abs(b) < 1e-12:
            q = qi * math.exp(-Di * t)
        else:
            q = qi / pow(1 + b * Di * t, 1.0 / b)
        rates.append({"month": m, "rate": q})
        # approximate monthly volume (rate in bbl/day -> 30.4375 days)
        cum += q * 30.4375
    return {"table": rates, "cumulative_bbl": cum}

# ---------- Tool 2: OPEX / Cost-per-barrel calculator ----------
class CostInputs(BaseModel):
    fixed_opex_usd_month: float = Field(..., description="Fixed monthly OPEX in USD")
    variable_opex_usd_per_bbl: float = Field(..., description="Variable OPEX per produced barrel in USD")
    monthly_rate_bpd: float = Field(..., description="Average month rate in barrels per day")

@tool("cost_per_barrel", args_schema=CostInputs, return_direct=False)
def cost_per_barrel(fixed_opex_usd_month: float, variable_opex_usd_per_bbl: float, monthly_rate_bpd: float) -> Dict[str, Any]:
    """Estimate cost per barrel for the month given OPEX and average production rate."""
    days = 30.4375
    prod_bbl = monthly_rate_bpd * days
    total_cost = fixed_opex_usd_month + variable_opex_usd_per_bbl * prod_bbl
    cpb = total_cost / prod_bbl if prod_bbl > 0 else float('inf')
    return {"month_days": days, "prod_bbl": prod_bbl, "total_cost_usd": total_cost, "cost_per_bbl_usd": cpb}

# ---------- Tool 3: Local policy / SOP lookup ----------
class LookupInputs(BaseModel):
    query: str = Field(..., description="Keywords to search for in local docs")

def _load_docs() -> List[Dict[str, str]]:
    base = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "docs")
    base = os.path.abspath(base)
    paths = glob.glob(os.path.join(base, "*.md"))
    docs = []
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            docs.append({"path": p, "content": f.read()})
    return docs

@tool("policy_lookup", args_schema=LookupInputs, return_direct=False)
def policy_lookup(query: str) -> Dict[str, Any]:
    """Keyword search across local Markdown docs; returns top matching snippets."""
    q = query.lower().strip()
    docs = _load_docs()
    matches = []
    for d in docs:
        content = d["content"]
        lower = content.lower()
        score = sum(lower.count(tok) for tok in q.split())
        if score > 0:
            # extract first matching line for context
            lines = content.splitlines()
            for i, line in enumerate(lines):
                if any(tok in line.lower() for tok in q.split()):
                    snippet = "\n".join(lines[max(0, i-1): min(len(lines), i+2)])
                    matches.append({"path": d["path"], "snippet": snippet, "score": score})
                    break
    matches.sort(key=lambda x: x["score"], reverse=True)
    return {"matches": matches[:5], "timestamp": datetime.utcnow().isoformat() + "Z"}
