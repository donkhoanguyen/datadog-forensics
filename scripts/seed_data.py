#!/usr/bin/env python3
"""Seed database with historical decision data for demo purposes."""
import sys
import os
from datetime import datetime, timedelta
import random
from uuid import uuid4

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.database import Decision, PromptVersion, Base
from app.config import settings

# Create database connection
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)

# Initialize database
Base.metadata.create_all(bind=engine)

def generate_historical_decisions(db, days=30, decisions_per_day=10):
    """Generate fake historical decisions."""
    
    # Create some prompt versions
    prompt_versions = [
        {"version": "v3.0", "policy_version": "loan_policy_v3.0", "description": "Initial policy"},
        {"version": "v3.1", "policy_version": "loan_policy_v3.1", "description": "Updated thresholds"},
        {"version": "v3.2", "policy_version": "loan_policy_v3.2", "description": "Current policy"},
    ]
    
    for pv in prompt_versions:
        existing = db.query(PromptVersion).filter(PromptVersion.version == pv["version"]).first()
        if not existing:
            prompt_version = PromptVersion(
                version=pv["version"],
                policy_version=pv["policy_version"],
                system_prompt=f"Policy version {pv['policy_version']}",
                description=pv["description"]
            )
            db.add(prompt_version)
    
    db.commit()
    
    # Generate decisions over time
    start_date = datetime.utcnow() - timedelta(days=days)
    current_date = start_date
    
    while current_date < datetime.utcnow():
        # Vary number of decisions per day
        num_decisions = random.randint(5, 15)
        
        for _ in range(num_decisions):
            # Random time within the day
            decision_time = current_date + timedelta(
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )
            
            # Generate loan application data
            credit_score = random.randint(550, 850)
            debt_to_income = random.uniform(0.2, 0.8)
            loan_amount = random.uniform(10000, 200000)
            
            # Determine outcome based on policy (simplified logic)
            # Policy v3.0: credit_score >= 700, dti <= 0.4
            # Policy v3.1: credit_score >= 680, dti <= 0.45
            # Policy v3.2: credit_score >= 650, dti <= 0.5
            
            # Use different policy versions over time
            if decision_time < start_date + timedelta(days=days//3):
                policy_version = "loan_policy_v3.0"
                prompt_version = "v3.0"
                approve = credit_score >= 700 and debt_to_income <= 0.4
            elif decision_time < start_date + timedelta(days=2*days//3):
                policy_version = "loan_policy_v3.1"
                prompt_version = "v3.1"
                approve = credit_score >= 680 and debt_to_income <= 0.45
            else:
                policy_version = "loan_policy_v3.2"
                prompt_version = "v3.2"
                approve = credit_score >= 650 and debt_to_income <= 0.5
            
            outcome = "APPROVE" if approve else "DENY"
            confidence = random.uniform(0.75, 0.95) if approve else random.uniform(0.65, 0.85)
            
            # Create decision
            decision = Decision(
                decision_id=str(uuid4()),
                outcome=outcome,
                policy_version=policy_version,
                prompt_version=prompt_version,
                model="gemini-1.5-pro",
                decisive_factors={
                    "credit_score": float(credit_score),
                    "debt_to_income": round(debt_to_income, 2)
                },
                non_decisive_factors=["loan_purpose", "annual_income"] if random.random() > 0.5 else [],
                confidence=confidence,
                timestamp=decision_time,
                raw_input={
                    "credit_score": credit_score,
                    "debt_to_income": debt_to_income,
                    "loan_amount": loan_amount,
                    "loan_purpose": random.choice(["home_improvement", "debt_consolidation", "business", "other"]),
                    "annual_income": random.uniform(40000, 150000)
                }
            )
            
            db.add(decision)
        
        current_date += timedelta(days=1)
    
    db.commit()
    print(f"Generated {days * decisions_per_day} historical decisions")

if __name__ == "__main__":
    db = SessionLocal()
    try:
        print("Seeding database with historical data...")
        generate_historical_decisions(db, days=30, decisions_per_day=10)
        print("Done!")
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

