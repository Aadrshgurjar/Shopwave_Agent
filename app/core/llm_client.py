"""
LLM Client for Gemini API Integration

Handles all communication with Google's Generative AI (Gemini) API.
Ensures structured JSON output for decision-making.
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

try:
    import google.genai as genai
    genai_package = "google.genai"
except ImportError:
    try:
        import google.generativeai as genai
        genai_package = "google.generativeai"
    except ImportError:
        genai = None
        genai_package = None

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Handles Gemini API calls for customer support decision-making.
    
    Features:
    - Structured JSON output validation
    - Safe error handling
    - Fallback mechanisms
    - Prompt engineering for consistent responses
    """

    def __init__(self):
        """Initialize Gemini API client."""
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = "gemini-2.0-flash"  # Latest Gemini model
        
        if not self.api_key:
            logger.warning("⚠️ GEMINI_API_KEY not found in .env file")
            self.client = None
        else:
            if genai is None:
                logger.error("❌ Gemini SDK not installed. Install google-genai.")
                self.client = None
            else:
                try:
                    if genai_package == "google.genai":
                        self.client = genai.Client(api_key=self.api_key)
                    else:
                        genai.configure(api_key=self.api_key)
                        self.client = genai.GenerativeModel(self.model_name)
                    logger.info("✅ Gemini API configured successfully using %s", genai_package)
                except Exception as e:
                    logger.error(f"❌ Failed to configure Gemini API: {e}")
                    self.client = None

    def make_decision(
        self,
        context: Dict[str, Any],
        ticket: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Use Gemini to make a support decision based on context and ticket.
        
        Args:
            context: Customer context (order, product, customer data)
            ticket: Support ticket data
        
        Returns:
            Decision dict with action, confidence, reason
        """
        if not self.client:
            logger.warning("⚠️ Gemini client not available, returning default decision")
            return self._fallback_decision("clarify")

        try:
            prompt = self._build_prompt(context, ticket)
            response = self._generate_from_llm(prompt)
            
            # Extract text from response
            response_text = self._extract_response_text(response)
            
            # Parse JSON from response
            decision = self._parse_response(response_text)
            
            # Validate decision structure
            if self._is_valid_decision(decision):
                logger.info(f"✅ LLM Decision: {decision['action']}")
                return decision
            else:
                logger.warning(f"⚠️ Invalid LLM response structure, using fallback")
                return self._fallback_decision("clarify")
                
        except Exception as e:
            logger.error(f"❌ LLM API Error: {e}")
            return self._fallback_decision("clarify")

    def _generate_from_llm(self, prompt: str):
        if not self.client:
            raise RuntimeError("Gemini client is not initialized")

        if hasattr(self.client, "models") and hasattr(self.client.models, "generate_content"):
            return self.client.models.generate_content(model=self.model_name, contents=prompt)

        if hasattr(self.client, "generate_content"):
            return self.client.generate_content(prompt)

        raise RuntimeError("Unsupported Gemini client interface")

    def _extract_response_text(self, response: Any) -> str:
        if hasattr(response, "text"):
            return response.text.strip()
        return str(response).strip()

    def _build_prompt(
        self,
        context: Dict[str, Any],
        ticket: Dict[str, Any]
    ) -> str:
        """
        Build a structured prompt for Gemini.
        
        Args:
            context: Customer context
            ticket: Support ticket
        
        Returns:
            Formatted prompt string
        """
        order = context.get("order") or {}
        customer = context.get("customer") or {}
        product = context.get("product") or {}
        
        # Extract ticket text
        ticket_subject = ticket.get("subject", "").strip()
        ticket_body = ticket.get("body", "").strip()
        ticket_text = f"{ticket_subject} {ticket_body}".lower()
        
        # Build detailed prompt
        prompt = f"""You are a customer support decision-making AI for an e-commerce company.

CUSTOMER CONTEXT:
- Name: {customer.get('name', 'Unknown')}
- Tier: {customer.get('tier', 'standard')}
- Email: {customer.get('email', 'N/A')}

ORDER DETAILS:
- Order ID: {order.get('order_id', 'N/A')}
- Status: {order.get('status', 'Unknown')}
- Amount: ${order.get('amount', 0)}
- Delivery Date: {order.get('delivery_date', 'N/A')}
- Refund Status: {order.get('refund_status', 'none')}

PRODUCT INFO:
- Name: {product.get('name', 'Unknown')}
- Return Window: {product.get('return_window_days', 30)} days

TICKET:
Subject: {ticket_subject}
Body: {ticket_body}

Based on the above information, analyze this support request and return ONLY a valid JSON object (no markdown, no extra text) with the following structure:

{{
    "action": "<one of: refund, warranty, cancel, exchange, clarify>",
    "confidence": <float between 0.0 and 1.0>,
    "reason": "<brief explanation>"
}}

Rules to consider:
1. If order is missing or None, recommend "clarify"
2. If already refunded, recommend "clarify" 
3. If "damaged" or "broken" in ticket → "refund" (high confidence)
4. If "wrong item" → "refund"
5. If "cancel" and order is "processing" → "cancel"
6. If "not working" or "defect" → "warranty"
7. If within return window and refund requested → "refund"
8. If outside return window but defect → "warranty"
9. If "exchange" mentioned → "exchange"
10. Default when unclear → "clarify"

Return ONLY the JSON object, nothing else."""

        return prompt

    def _parse_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Parse JSON response from LLM.
        
        Args:
            response_text: Raw text response from Gemini
        
        Returns:
            Parsed decision dict or None
        """
        try:
            # Try to extract JSON from response
            # Handle cases where LLM might add markdown
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0].strip()
            else:
                json_str = response_text.strip()
            
            # Parse JSON
            decision = json.loads(json_str)
            return decision
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON Parse Error: {e}")
            logger.debug(f"Response text: {response_text}")
            return None
        except Exception as e:
            logger.error(f"❌ Parse Error: {e}")
            return None

    def _is_valid_decision(self, decision: Optional[Dict[str, Any]]) -> bool:
        """
        Validate decision structure.
        
        Args:
            decision: Decision dict to validate
        
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(decision, dict):
            return False
        
        required_fields = {"action", "confidence", "reason"}
        if not all(field in decision for field in required_fields):
            return False
        
        # Validate action
        valid_actions = {"refund", "warranty", "cancel", "exchange", "clarify"}
        if decision.get("action") not in valid_actions:
            return False
        
        # Validate confidence
        try:
            confidence = float(decision.get("confidence", -1))
            if not (0.0 <= confidence <= 1.0):
                return False
        except (ValueError, TypeError):
            return False
        
        # Validate reason
        if not isinstance(decision.get("reason"), str) or not decision.get("reason").strip():
            return False
        
        return True

    def _fallback_decision(self, action: str) -> Dict[str, Any]:
        """
        Return a safe fallback decision.
        
        Args:
            action: Action type to use in fallback
        
        Returns:
            Safe decision dict
        """
        return {
            "action": action,
            "confidence": 0.5,
            "reason": "Fallback decision due to LLM unavailability"
        }


# Global instance
_llm_client = None


def get_llm_client() -> LLMClient:
    """Get or create LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
