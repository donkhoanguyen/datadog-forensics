"""Replay service for re-running decisions with different prompt versions."""
import logging
from typing import Dict, Any
from sqlalchemy.orm import Session
from ddtrace import tracer

from app.models.database import Decision, PromptVersion
from app.services.gemini_service import GeminiService
from app.services.decision_service import DecisionService

logger = logging.getLogger(__name__)


class ReplayService:
    """Service for replaying decisions with different prompt versions."""
    
    def __init__(self, db: Session):
        self.db = db
        self.gemini_service = GeminiService()
        self.decision_service = DecisionService(db)
    
    @tracer.wrap(name="replay_decision", service="decision-forensics")
    def replay_decision(self, decision_id: str, prompt_version: str) -> Dict[str, Any]:
        """
        Replay a decision with a different prompt version.
        
        Args:
            decision_id: Original decision ID
            prompt_version: Prompt version to replay with
            
        Returns:
            Comparison dictionary with original and replayed decisions
        """
        # Get original decision
        original = self.db.query(Decision).filter(Decision.decision_id == decision_id).first()
        if not original:
            raise ValueError(f"Decision {decision_id} not found")
        
        # Get prompt version details
        prompt_version_obj = self.db.query(PromptVersion).filter(
            PromptVersion.version == prompt_version
        ).first()
        
        if not prompt_version_obj:
            raise ValueError(f"Prompt version {prompt_version} not found")
        
        # Re-run decision with old prompt version
        replayed_decision = self.gemini_service.make_decision(
            original.raw_input,
            policy_version=prompt_version_obj.policy_version,
            prompt_version=prompt_version
        )
        
        # Add Datadog tags
        tracer.current_span().set_tag("original_decision_id", decision_id)
        tracer.current_span().set_tag("replay_prompt_version", prompt_version)
        tracer.current_span().set_tag("outcome_changed", original.outcome != replayed_decision.outcome)
        
        # Emit metric
        try:
            from ddtrace import statsd
            statsd.increment("decision.replay.count", tags=[f"outcome_changed:{original.outcome != replayed_decision.outcome}"])
        except ImportError:
            pass
        
        # Compare outcomes
        outcome_changed = original.outcome != replayed_decision.outcome
        
        # Compare decisive factors
        factors_changed = original.decisive_factors != replayed_decision.decisive_factors
        
        return {
            "original": {
                "decision_id": original.decision_id,
                "outcome": original.outcome,
                "policy_version": original.policy_version,
                "prompt_version": original.prompt_version,
                "decisive_factors": original.decisive_factors,
                "confidence": original.confidence,
                "timestamp": original.timestamp.isoformat() + "Z"
            },
            "replayed": {
                "decision_id": replayed_decision.decision_id,
                "outcome": replayed_decision.outcome,
                "policy_version": replayed_decision.policy_version,
                "prompt_version": replayed_decision.prompt_version,
                "decisive_factors": replayed_decision.decisive_factors,
                "confidence": replayed_decision.confidence,
                "timestamp": replayed_decision.timestamp
            },
            "comparison": {
                "outcome_changed": outcome_changed,
                "factors_changed": factors_changed,
                "confidence_delta": replayed_decision.confidence - original.confidence
            }
        }

