"""Gemini Vertex AI integration with structured output enforcement."""
import json
import logging
import os
from typing import Dict, Any
from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel
from app.config import settings
from app.models.decision import DecisionSchema

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for interacting with Gemini via Vertex AI."""
    
    def __init__(self):
        """Initialize Vertex AI and Gemini model."""
        # Set GOOGLE_APPLICATION_CREDENTIALS if provided in config
        if settings.google_application_credentials and not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = settings.google_application_credentials
            logger.info(f"Set GOOGLE_APPLICATION_CREDENTIALS to {settings.google_application_credentials}")
        
        aiplatform.init(project=settings.gcp_project_id, location=settings.gcp_location)
        self.model = GenerativeModel(settings.gemini_model)
        self.policy_thresholds = {
            "credit_score_min": 650,
            "debt_to_income_max": 0.5
        }
    
    def _build_system_prompt(self, policy_version: str, prompt_version: str) -> str:
        """Build system prompt that enforces structured JSON-only output."""
        return f"""You are a loan approval decision system. You MUST return ONLY valid JSON matching the exact schema below. No explanations, no markdown, no additional text.

Policy Version: {policy_version}
Prompt Version: {prompt_version}

Decision Rules:
- Credit score threshold: {self.policy_thresholds['credit_score_min']}
- Maximum debt-to-income ratio: {self.policy_thresholds['debt_to_income_max']}

You MUST return a JSON object with this EXACT structure:
{{
  "decision_id": "uuid-string",
  "outcome": "APPROVE" or "DENY",
  "policy_version": "{policy_version}",
  "prompt_version": "{prompt_version}",
  "model": "{settings.gemini_model}",
  "decisive_factors": {{
    "credit_score": <number>,
    "debt_to_income": <number>
  }},
  "non_decisive_factors": ["array", "of", "strings"],
  "confidence": <number between 0.0 and 1.0>,
  "timestamp": "ISO-8601-timestamp"
}}

Return ONLY the JSON object. Nothing else."""

    def make_decision(
        self, 
        loan_input: Dict[str, Any], 
        policy_version: str = "loan_policy_v3.2",
        prompt_version: str = "v3.2"
    ) -> DecisionSchema:
        """
        Make a loan decision using Gemini with strict schema enforcement.
        
        Args:
            loan_input: Loan application input dictionary
            policy_version: Policy version identifier
            prompt_version: Prompt version identifier
            
        Returns:
            Validated DecisionSchema
            
        Raises:
            ValueError: If LLM output doesn't match schema after retries
        """
        system_prompt = self._build_system_prompt(policy_version, prompt_version)
        
        user_prompt = f"""Evaluate this loan application and return ONLY the JSON decision object:

Credit Score: {loan_input.get('credit_score')}
Debt-to-Income Ratio: {loan_input.get('debt_to_income')}
Loan Amount: ${loan_input.get('loan_amount'):,.2f}
Loan Purpose: {loan_input.get('loan_purpose', 'not specified')}
Annual Income: ${loan_input.get('annual_income', 0):,.2f}

Return the decision JSON object only."""

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(
                    f"{system_prompt}\n\n{user_prompt}",
                    generation_config={
                        "temperature": 0.1,
                        "max_output_tokens": 500,
                    }
                )
                
                # Extract text from response
                if not response or not response.text:
                    raise ValueError("Empty response from Gemini")
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.startswith("```"):
                    response_text = response_text[3:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                response_text = response_text.strip()
                
                # Parse and validate JSON
                decision_dict = json.loads(response_text)
                
                # Validate against Pydantic schema
                decision = DecisionSchema(**decision_dict)
                
                logger.info(f"Successfully generated decision {decision.decision_id} on attempt {attempt + 1}")
                return decision
                
            except json.JSONDecodeError as e:
                logger.warning(f"JSON decode error on attempt {attempt + 1}: {e}")
                if attempt == max_retries - 1:
                    raise ValueError(f"Failed to parse JSON after {max_retries} attempts. Last response: {response_text[:200]}")
                    
            except Exception as e:
                logger.warning(f"Error on attempt {attempt + 1}: {e}")
                if attempt == max_retries - 1:
                    raise ValueError(f"Failed to generate valid decision after {max_retries} attempts: {str(e)}")
        
        raise ValueError("Failed to generate valid decision after all retries")

