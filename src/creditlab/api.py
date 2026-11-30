import os
from pathlib import Path

import numpy as np
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from .economics import Assumptions, discount, expected_cashflows, monthly_hazard, schedule


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    principal: float = Field(ge=100, le=25000)
    nominal_annual_rate: float = Field(ge=0, le=0.60)
    annual_pd: float = Field(ge=0, le=1)
    annual_discount: float = Field(ge=0, le=0.5)
    recovery_rate: float = Field(ge=0, le=1)
    acquisition_cost: float = Field(default=60, ge=0, le=1000)


def create_app():
    report = Path(os.environ.get("CREDITLAB_REPORT", "reports/report.html"))
    app = FastAPI(title="Credit Decision Lab", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "scope": "synthetic calculator; not a lending decision service"}

    @app.get("/")
    def index():
        return FileResponse(report, media_type="text/html")

    @app.post("/scenario")
    def scenario(data: Scenario):
        assumptions = Assumptions(
            annual_discount=data.annual_discount,
            recovery_rate=data.recovery_rate,
            acquisition_cost=data.acquisition_cost,
        )
        flows = expected_cashflows(
            data.principal, data.nominal_annual_rate, data.annual_pd, assumptions
        )
        payment, _ = schedule(data.principal, data.nominal_annual_rate)
        return {
            "expected_npv": float(discount(flows, data.annual_discount)),
            "monthly_payment": float(payment),
            "monthly_hazard": float(monthly_hazard(data.annual_pd)),
            "cashflows": [
                {"month": i, "expected_cashflow": float(x)} for i, x in enumerate(np.asarray(flows))
            ],
            "scope": "12-month hypothetical loan; constant hazard, default before payment, "
            "two-month recovery lag, £2 monthly servicing, no prepayment or tax; "
            "not an applicant score or financial recommendation",
        }

    return app
