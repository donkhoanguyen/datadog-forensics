"""API routes for decision forensics."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta

from app.models.decision import DecisionSchema, LoanApplicationInput
from app.models.database import Decision
from app.services.decision_service import DecisionService
from app.services.replay_service import ReplayService
from app.services.drift_service import DriftService
from app.database import get_db

router = APIRouter(prefix="/api", tags=["decisions"])


@router.post("/decisions", response_model=DecisionSchema, status_code=201)
async def create_decision(
    loan_input: LoanApplicationInput,
    policy_version: str = Query(default="loan_policy_v3.2", description="Policy version"),
    prompt_version: str = Query(default="v3.2", description="Prompt version"),
    db: Session = Depends(get_db)
):
    """Create a new loan decision."""
    service = DecisionService(db)
    try:
        decision = service.create_decision(loan_input, policy_version, prompt_version)
        return decision
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/decisions", response_model=List[dict])
async def list_decisions(
    outcome: Optional[str] = Query(None, description="Filter by outcome (APPROVE/DENY)"),
    policy_version: Optional[str] = Query(None, description="Filter by policy version"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List decisions with optional filters."""
    service = DecisionService(db)
    decisions = service.list_decisions(outcome=outcome, policy_version=policy_version, limit=limit, offset=offset)
    
    # Convert to dict format for response
    return [
        {
            "decision_id": d.decision_id,
            "outcome": d.outcome,
            "policy_version": d.policy_version,
            "prompt_version": d.prompt_version,
            "model": d.model,
            "decisive_factors": d.decisive_factors,
            "non_decisive_factors": d.non_decisive_factors or [],
            "confidence": d.confidence,
            "timestamp": d.timestamp.isoformat() + "Z",
            "raw_input": d.raw_input
        }
        for d in decisions
    ]


@router.get("/decisions/{decision_id}", response_model=dict)
async def get_decision(decision_id: str, db: Session = Depends(get_db)):
    """Get a single decision by ID."""
    service = DecisionService(db)
    decision = service.get_decision(decision_id)
    
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    
    return {
        "decision_id": decision.decision_id,
        "outcome": decision.outcome,
        "policy_version": decision.policy_version,
        "prompt_version": decision.prompt_version,
        "model": decision.model,
        "decisive_factors": decision.decisive_factors,
        "non_decisive_factors": decision.non_decisive_factors or [],
        "confidence": decision.confidence,
        "timestamp": decision.timestamp.isoformat() + "Z",
        "raw_input": decision.raw_input
    }


@router.post("/decisions/{decision_id}/replay", response_model=dict)
async def replay_decision(
    decision_id: str,
    prompt_version: str = Query(..., description="Prompt version to replay with"),
    db: Session = Depends(get_db)
):
    """Replay a decision with a different prompt version."""
    replay_service = ReplayService(db)
    try:
        comparison = replay_service.replay_decision(decision_id, prompt_version)
        return comparison
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/drift", response_model=dict)
async def get_drift(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """Get drift analysis of decision factors over time."""
    drift_service = DriftService(db)
    start_date = datetime.utcnow() - timedelta(days=days)
    drift_data = drift_service.analyze_drift(start_date)
    return drift_data

