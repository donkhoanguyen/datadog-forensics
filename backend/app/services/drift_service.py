"""Drift service for analyzing decision patterns over time."""
import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.models.database import Decision

logger = logging.getLogger(__name__)


class DriftService:
    """Service for analyzing decision drift over time."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze_drift(self, start_date: datetime) -> Dict[str, Any]:
        """
        Analyze drift in decision factors over time.
        
        Args:
            start_date: Start date for analysis
            
        Returns:
            Dictionary with drift analysis data
        """
        # Get all decisions since start_date
        decisions = self.db.query(Decision).filter(
            Decision.timestamp >= start_date
        ).order_by(Decision.timestamp).all()
        
        if not decisions:
            return {
                "period": {
                    "start": start_date.isoformat() + "Z",
                    "end": datetime.utcnow().isoformat() + "Z"
                },
                "total_decisions": 0,
                "by_outcome": {},
                "by_decisive_factor": {},
                "time_series": []
            }
        
        # Aggregate by outcome
        by_outcome = {}
        for decision in decisions:
            outcome = decision.outcome
            if outcome not in by_outcome:
                by_outcome[outcome] = 0
            by_outcome[outcome] += 1
        
        # Aggregate by decisive factors
        by_decisive_factor = {}
        for decision in decisions:
            for factor_name, factor_value in decision.decisive_factors.items():
                if factor_name not in by_decisive_factor:
                    by_decisive_factor[factor_name] = {
                        "count": 0,
                        "total_value": 0.0,
                        "min": float('inf'),
                        "max": float('-inf'),
                        "by_outcome": {"APPROVE": 0, "DENY": 0}
                    }
                
                stats = by_decisive_factor[factor_name]
                stats["count"] += 1
                stats["total_value"] += factor_value
                stats["min"] = min(stats["min"], factor_value)
                stats["max"] = max(stats["max"], factor_value)
                stats["by_outcome"][decision.outcome] += 1
        
        # Calculate averages
        for factor_name, stats in by_decisive_factor.items():
            if stats["count"] > 0:
                stats["avg"] = stats["total_value"] / stats["count"]
            else:
                stats["avg"] = 0.0
            del stats["total_value"]  # Remove total, keep avg
        
        # Time series: group by day
        time_series = []
        current_date = start_date.date()
        end_date = datetime.utcnow().date()
        
        while current_date <= end_date:
            day_start = datetime.combine(current_date, datetime.min.time())
            day_end = day_start + timedelta(days=1)
            
            day_decisions = [
                d for d in decisions
                if day_start <= d.timestamp < day_end
            ]
            
            day_stats = {
                "date": current_date.isoformat(),
                "total": len(day_decisions),
                "approve": sum(1 for d in day_decisions if d.outcome == "APPROVE"),
                "deny": sum(1 for d in day_decisions if d.outcome == "DENY"),
                "avg_confidence": sum(d.confidence for d in day_decisions) / len(day_decisions) if day_decisions else 0.0
            }
            
            # Aggregate decisive factors for this day
            day_factors = {}
            for decision in day_decisions:
                for factor_name, factor_value in decision.decisive_factors.items():
                    if factor_name not in day_factors:
                        day_factors[factor_name] = []
                    day_factors[factor_name].append(factor_value)
            
            # Calculate averages for each factor
            for factor_name, values in day_factors.items():
                day_stats[f"avg_{factor_name}"] = sum(values) / len(values) if values else 0.0
            
            time_series.append(day_stats)
            current_date += timedelta(days=1)
        
        return {
            "period": {
                "start": start_date.isoformat() + "Z",
                "end": datetime.utcnow().isoformat() + "Z"
            },
            "total_decisions": len(decisions),
            "by_outcome": by_outcome,
            "by_decisive_factor": by_decisive_factor,
            "time_series": time_series
        }

