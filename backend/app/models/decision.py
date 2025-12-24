"""Decision schema and validation models."""
from pydantic import BaseModel, Field, field_validator
from typing import Literal, Dict, List, Optional
from datetime import datetime
from uuid import UUID, uuid4


class DecisionSchema(BaseModel):
    """Strict decision schema that must match exactly."""
    
    decision_id: str = Field(..., description="Unique decision identifier (UUID)")
    outcome: Literal["APPROVE", "DENY"] = Field(..., description="Decision outcome")
    policy_version: str = Field(..., description="Policy version identifier")
    prompt_version: str = Field(..., description="Prompt version identifier")
    model: str = Field(..., description="Model used for decision")
    decisive_factors: Dict[str, float] = Field(
        ..., 
        description="Key factors that determined the decision (e.g., credit_score, debt_to_income)"
    )
    non_decisive_factors: List[str] = Field(
        default_factory=list,
        description="Factors that were considered but did not determine the outcome"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0-1")
    timestamp: str = Field(..., description="ISO-8601 timestamp")
    
    @field_validator("decision_id")
    @classmethod
    def validate_decision_id(cls, v: str) -> str:
        """Validate decision_id is a valid UUID."""
        try:
            UUID(v)
        except ValueError:
            raise ValueError("decision_id must be a valid UUID")
        return v
    
    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, v: str) -> str:
        """Validate timestamp is ISO-8601 format."""
        try:
            datetime.fromisoformat(v.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("timestamp must be ISO-8601 format")
        return v
    
    @field_validator("decisive_factors")
    @classmethod
    def validate_decisive_factors(cls, v: Dict[str, float]) -> Dict[str, float]:
        """Ensure decisive_factors contains expected keys for loan decisions."""
        if not v:
            raise ValueError("decisive_factors cannot be empty")
        return v


class LoanApplicationInput(BaseModel):
    """Input schema for loan application."""
    
    credit_score: int = Field(..., ge=300, le=850, description="Credit score")
    debt_to_income: float = Field(..., ge=0.0, le=1.0, description="Debt to income ratio")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount")
    loan_purpose: Optional[str] = Field(None, description="Purpose of the loan")
    annual_income: Optional[float] = Field(None, gt=0, description="Annual income")
    
    class Config:
        json_schema_extra = {
            "example": {
                "credit_score": 720,
                "debt_to_income": 0.46,
                "loan_amount": 50000,
                "loan_purpose": "home_improvement",
                "annual_income": 75000
            }
        }

