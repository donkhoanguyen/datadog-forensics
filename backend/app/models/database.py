"""Database models using SQLAlchemy."""
from sqlalchemy import Column, String, Float, DateTime, JSON, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
import uuid

Base = declarative_base()


class Decision(Base):
    """Decision table storing structured decision objects."""
    
    __tablename__ = "decisions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id = Column(String, unique=True, nullable=False, index=True)
    outcome = Column(String, nullable=False, index=True)  # APPROVE or DENY
    policy_version = Column(String, nullable=False, index=True)
    prompt_version = Column(String, nullable=False)
    model = Column(String, nullable=False)
    decisive_factors = Column(JSON, nullable=False)  # Dict[str, float]
    non_decisive_factors = Column(JSON, nullable=True)  # List[str]
    confidence = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Store raw input for replay
    raw_input = Column(JSON, nullable=False)  # LoanApplicationInput as JSON
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Composite index for common queries
    __table_args__ = (
        Index("idx_outcome_policy_version", "outcome", "policy_version"),
        Index("idx_timestamp_outcome", "timestamp", "outcome"),
    )


class PromptVersion(Base):
    """Prompt version storage for replay functionality."""
    
    __tablename__ = "prompt_versions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    version = Column(String, unique=True, nullable=False, index=True)  # e.g., "v3.2"
    policy_version = Column(String, nullable=False)  # e.g., "loan_policy_v3.2"
    system_prompt = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Optional metadata
    description = Column(Text, nullable=True)

