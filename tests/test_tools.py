from app.tools import decline_curve_forecast, cost_per_barrel, policy_lookup

def test_decline_curve_forecast():
    out = decline_curve_forecast.invoke({"qi": 1000, "Di": 0.6, "b": 0.9, "months": 6})
    assert "table" in out and len(out["table"]) == 6

def test_cost_per_barrel():
    out = cost_per_barrel.invoke({"fixed_opex_usd_month": 10000, "variable_opex_usd_per_bbl": 8, "monthly_rate_bpd": 500})
    assert out["cost_per_bbl_usd"] > 0

def test_policy_lookup():
    out = policy_lookup.invoke({"query": "safety"})
    assert "matches" in out
