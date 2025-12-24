"""Decision service for creating and managing decisions."""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import uuid4
from sqlalchemy.orm import Session
from sqlalchemy import desc
from ddtrace import tracer

from app.models.decision import DecisionSchema, LoanApplicationInput
from app.models.database import Decision
from app.services.gemini_service import GeminiService

logger = logging.getLogger(__name__)


class DecisionService:
    """Service for managing loan decisions."""
    
    def __init__(self, db: Session):
        self.db = db
        self.gemini_service = GeminiService()
    
    @tracer.wrap(name="loan_decision", service="decision-forensics")
    def create_decision(
        self, 
        loan_input: LoanApplicationInput,
        policy_version: str = "loan_policy_v3.2",
        prompt_version: str = "v3.2"
    ) -> DecisionSchema:
        """
        Create a new loan decision.
        
        Args:
            loan_input: Loan application input
            policy_version: Policy version to use
            prompt_version: Prompt version to use
            
        Returns:
            DecisionSchema with decision details
        """
        # Generate decision using Gemini
        decision = self.gemini_service.make_decision(
            loan_input.dict(),
            policy_version=policy_version,
            prompt_version=prompt_version
        )
        
        # Ensure decision_id and timestamp are set
        if not decision.decision_id:
            decision.decision_id = str(uuid4())
        if not decision.timestamp:
            decision.timestamp = datetime.utcnow().isoformat() + "Z"
        
        # Add Datadog tags
        tracer.current_span().set_tag("decision_id", decision.decision_id)
        tracer.current_span().set_tag("outcome", decision.outcome)
        tracer.current_span().set_tag("policy_version", decision.policy_version)
        tracer.current_span().set_tag("model", decision.model)
        tracer.current_span().set_tag("confidence", decision.confidence)
        
        # Emit custom metrics
        try:
            from ddtrace import statsd
            statsd.increment("decision.count", tags=[f"outcome:{decision.outcome}", f"policy_version:{policy_version}"])
            statsd.gauge("decision.confidence", decision.confidence, tags=[f"outcome:{decision.outcome}"])
        except ImportError:
            # Fallback if statsd not available
            logger.warning("Datadog statsd not available, skipping metrics")
        
        # Store in database
        db_decision = Decision(
            decision_id=decision.decision_id,
            outcome=decision.outcome,
            policy_version=decision.policy_version,
            prompt_version=decision.prompt_version,
            model=decision.model,
            decisive_factors=decision.decisive_factors,
            non_decisive_factors=decision.non_decisive_factors,
            confidence=decision.confidence,
            timestamp=datetime.fromisoformat(decision.timestamp.replace("Z", "+00:00")),
            raw_input=loan_input.dict()
        )
        
        self.db.add(db_decision)
        self.db.commit()
        self.db.refresh(db_decision)
        
        logger.info(f"Created decision {decision.decision_id} with outcome {decision.outcome}")
        
        return decision
    
    def get_decision(self, decision_id: str) -> Optional[Decision]:
        """Get a decision by ID."""
        return self.db.query(Decision).filter(Decision.decision_id == decision_id).first()
    
    def list_decisions(
        self,
        outcome: Optional[str] = None,
        policy_version: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Decision]:
        """List decisions with optional filters."""
        query = self.db.query(Decision)
        
        if outcome:
            query = query.filter(Decision.outcome == outcome)
        if policy_version:
            query = query.filter(Decision.policy_version == policy_version)
        
        return query.order_by(desc(Decision.timestamp)).limit(limit).offset(offset).all()
    
    def to_decision_schema(self, db_decision: Decision) -> DecisionSchema:
        """Convert database Decision to DecisionSchema."""
        return DecisionSchema(
            decision_id=db_decision.decision_id,
            outcome=db_decision.outcome,
            policy_version=db_decision.policy_version,
            prompt_version=db_decision.prompt_version,
            model=db_decision.model,
            decisive_factors=db_decision.decisive_factors,
            non_decisive_factors=db_decision.non_decisive_factors or [],
            confidence=db_decision.confidence,
            timestamp=db_decision.timestamp.isoformat() + "Z"
        )

