"""
Reply Generator - Generates human-like customer responses using Gemini AI

This module creates empathetic, professional responses to customer support tickets
based on the action taken and ticket context.
"""

import logging
from typing import Dict, Any, Optional
from app.core.llm_client import get_llm_client

logger = logging.getLogger(__name__)


class ReplyGenerator:
    """
    Generates AI-powered customer responses.
    
    Features:
    - Empathetic tone
    - Action-aware responses
    - Safe fallback templates
    """

    def __init__(self):
        """Initialize reply generator with LLM client."""
        self.llm_client = get_llm_client()

    def generate_reply(
        self,
        ticket: Dict[str, Any],
        context: Dict[str, Any],
        decision: Dict[str, Any]
    ) -> str:
        """
        Generate a customer-facing reply message.
        
        Args:
            ticket: Support ticket data
            context: Customer context (order, product, customer)
            decision: AI decision (action, confidence, reason)
        
        Returns:
            Generated reply message
        """
        try:
            # Get action from decision
            action = decision.get("action", "clarify")
            
            # Use template-based responses for safety
            reply = self._generate_reply_prompt(ticket, context, decision, action)
            
            if not reply:
                reply = self._template_response(action, context)
            
            return reply
            
        except Exception as e:
            logger.error(f"❌ Reply generation error: {e}")
            return self._template_response("clarify", context)

    def _generate_reply_prompt(
        self,
        ticket: Dict[str, Any],
        context: Dict[str, Any],
        decision: Dict[str, Any],
        action: str
    ) -> Optional[str]:
        """
        Generate reply using LLM if available.
        
        Args:
            ticket: Support ticket
            context: Customer context
            decision: AI decision
            action: Action type
        
        Returns:
            Generated reply or None
        """
        if not self.llm_client.client:
            return None

        try:
            customer = context.get("customer") or {}
            order = context.get("order") or {}
            
            prompt = f"""You are a professional and empathetic customer support representative.

CUSTOMER: {customer.get('name', 'Valued Customer')}
ORDER: {order.get('order_id', 'N/A')} (${order.get('amount', 0)})

TICKET:
Subject: {ticket.get('subject', '')}
Body: {ticket.get('body', '')}

DECISION MADE:
- Action: {action}
- Reason: {decision.get('reason', 'Issue analysis')}

Write a SHORT (2-3 sentences), empathetic, professional customer service response that:
1. Acknowledges their issue
2. Explains what we're doing
3. Sets expectations for next steps

Tone: Professional, warm, solution-oriented.
Do NOT include generic templates or "We appreciate your business" platitudes.
Make it specific to their situation and the action taken."""

            response = self.llm_client.client.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.warning(f"⚠️ LLM reply generation failed: {e}")
            return None

    def _template_response(self, action: str, context: Dict[str, Any]) -> str:
        """
        Return template-based response as fallback.
        
        Args:
            action: Action type
            context: Customer context
        
        Returns:
            Template response
        """
        customer_name = (context.get("customer") or {}).get("name", "Valued Customer")
        
        templates = {
            "refund": f"Thank you for contacting us, {customer_name}. We've reviewed your request and approved a refund. You can expect to see the credit back to your original payment method within 3-5 business days.",
            
            "warranty": f"Thank you for reaching out, {customer_name}. Your product is covered under our warranty program. We'll coordinate with our warranty team to resolve this issue for you.",
            
            "cancel": f"Hello {customer_name}, we've successfully cancelled your order. If you haven't received confirmation, please check your email shortly.",
            
            "exchange": f"Thank you {customer_name}. We've initiated an exchange for your order. Our team will contact you shortly with details.",
            
            "clarify": f"Hello {customer_name}, thank you for contacting us. To better assist you, could you please provide your order ID or more details about your concern?"
        }
        
        return templates.get(action, templates["clarify"])


# Global instance
_reply_generator = None


def get_reply_generator() -> ReplyGenerator:
    """Get or create reply generator instance."""
    global _reply_generator
    if _reply_generator is None:
        _reply_generator = ReplyGenerator()
    return _reply_generator
