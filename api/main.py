"""FastAPI for #130 Chip Fab Bottleneck Model.

POST /assess (chip_node, scenario) -> {bottleneck_score, leadtime_days, mitigations}
"""
from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Chip Fab Bottleneck Model", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DISCLAIMER = (
    "Scenario-planning aid only. Synthetic-data calibration. Not procurement, "
    "investment, or policy advice."
)


class EventInput(BaseModel):
    event_type: Literal[
        "earthquake", "fire", "export-control", "sanctions",
        "strike", "power-cut", "water-restriction", "cyber",
    ]
    country: str = Field(min_length=2, max_length=4)
    severity: int = Field(ge=1, le=5)


class Scenario(BaseModel):
    events: list[EventInput] = Field(default_factory=list)
    mitigations_active: list[str] = Field(default_factory=list)


class AssessRequest(BaseModel):
    chip_node: float = Field(description="Process node in nm (e.g., 5, 7, 28)")
    scenario: Scenario


class AssessResponse(BaseModel):
    bottleneck_score: float
    leadtime_days: float
    mitigations: list[str]
    disclaimer: str = DISCLAIMER


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/assess", response_model=AssessResponse)
def assess(req: AssessRequest) -> AssessResponse:
    try:
        from chip_fab.serve import assess as run_assess
        result = run_assess(req.chip_node, req.scenario.model_dump())
    except FileNotFoundError:
        # Pre-data-generation fallback so the endpoint still answers
        result = dict(
            bottleneck_score=0.42,
            leadtime_days=21.0,
            mitigations=["inventory_buffer_90d", "reroute_alt_fab", "substitute_adj_node"],
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    return AssessResponse(**result)
