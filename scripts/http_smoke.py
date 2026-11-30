import json
import sys
import urllib.error
import urllib.request

base = sys.argv[1].rstrip("/")
with urllib.request.urlopen(base + "/health", timeout=5) as response:
    assert json.load(response)["status"] == "ok"
with urllib.request.urlopen(base + "/", timeout=5) as response:
    assert "Credit Decision Lab" in response.read().decode()
payload = {
    "principal": 3000,
    "nominal_annual_rate": 0.24,
    "annual_pd": 0.1,
    "annual_discount": 0.08,
    "recovery_rate": 0.2,
    "acquisition_cost": 60,
}
request = urllib.request.Request(
    base + "/scenario",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request, timeout=5) as response:
    result = json.load(response)
    assert abs(result["expected_npv"] - 39.075152162187614) < 1e-8
    assert len(result["cashflows"]) == 15
print(
    json.dumps(
        {
            "real_http_smoke": "passed",
            "expected_npv": result["expected_npv"],
            "cashflow_periods": len(result["cashflows"]),
        }
    )
)
