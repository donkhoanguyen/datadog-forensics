#!/usr/bin/env python3
"""Generate traffic to test the decision forensics system."""
import requests
import time
import random
import sys
from datetime import datetime

API_URL = "http://localhost:8000"

def generate_loan_application():
    """Generate a random loan application."""
    return {
        "credit_score": random.randint(550, 850),
        "debt_to_income": round(random.uniform(0.2, 0.8), 2),
        "loan_amount": round(random.uniform(10000, 200000), 2),
        "loan_purpose": random.choice(["home_improvement", "debt_consolidation", "business", "other"]),
        "annual_income": round(random.uniform(40000, 150000), 2)
    }

def create_decision(loan_app, policy_version="loan_policy_v3.2", prompt_version="v3.2"):
    """Create a decision via API."""
    try:
        response = requests.post(
            f"{API_URL}/api/decisions",
            json=loan_app,
            params={
                "policy_version": policy_version,
                "prompt_version": prompt_version
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error creating decision: {e}")
        return None

def main():
    """Generate traffic for demo."""
    num_requests = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    delay = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    
    print(f"Generating {num_requests} decisions with {delay}s delay between requests...")
    print(f"API URL: {API_URL}\n")
    
    results = {"success": 0, "error": 0, "approve": 0, "deny": 0}
    
    for i in range(num_requests):
        loan_app = generate_loan_application()
        print(f"[{i+1}/{num_requests}] Creating decision for credit_score={loan_app['credit_score']}, dti={loan_app['debt_to_income']}...")
        
        decision = create_decision(loan_app)
        
        if decision:
            results["success"] += 1
            outcome = decision.get("outcome", "UNKNOWN")
            if outcome == "APPROVE":
                results["approve"] += 1
            elif outcome == "DENY":
                results["deny"] += 1
            print(f"  ✓ Decision created: {outcome} (confidence: {decision.get('confidence', 0)*100:.1f}%)")
        else:
            results["error"] += 1
            print(f"  ✗ Failed to create decision")
        
        if i < num_requests - 1:
            time.sleep(delay)
    
    print(f"\n=== Summary ===")
    print(f"Total: {num_requests}")
    print(f"Success: {results['success']}")
    print(f"Errors: {results['error']}")
    print(f"Approved: {results['approve']}")
    print(f"Denied: {results['deny']}")

if __name__ == "__main__":
    main()

