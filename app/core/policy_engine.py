"""
Policy Engine - LLM-based Decision Making with Safety Layer

This module handles customer support decisions using:
1. Gemini AI for intelligent analysis
2. Business rule safety layer to enforce non-negotiable rules
3. Fallback mechanisms for safety
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional
from app.core.llm_client import get_llm_client

logger = logging.getLogger(__name__)


class PolicyEngine:
    """
    Makes support decisions using Gemini LLM with business rule validation.
    
    Workflow:
    1. Get LLM decision
    2. Apply business rule validations
    3. Return final decision
    """

    def __init__(self):
        """Initialize policy engine with LLM client."""
        self.llm_client = get_llm_client()

    def evaluate(self, ctx: Dict[str, Any], ticket: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a support ticket and make a decision.
        
        Args:
            ctx: Context dict with customer, order, product data
            ticket: Support ticket data
        
        Returns:
            Decision dict with action, confidence, reason
        """
        # Extract context safely
        order = ctx.get("order")
        product = ctx.get("product")
        customer = ctx.get("customer")
        
        # ====================================
        # STEP 1: QUICK VALIDATION RULES
        # ====================================
        # These are safety overrides that should not be ignored
        
        # Rule 1: Missing order → Clarify
        if not order:
            return {
                "action": "clarify",
                "confidence": 0.9,
                "reason": "Missing order ID - cannot process without order"
            }
        
        # Rule 2: Already refunded → Cannot refund twice
        if order.get("refund_status") == "refunded":
            return {
                "action": "clarify",
                "confidence": 0.95,
                "reason": "Order already refunded - cannot process duplicate refund"
            }
        
        # ====================================
        # STEP 2: GET LLM DECISION
        # ====================================
        llm_decision = self.llm_client.make_decision(ctx, ticket)
        
        logger.info(f"📊 LLM Decision: {llm_decision['action']} (confidence: {llm_decision['confidence']:.2f})")
        
        # ====================================
        # STEP 3: APPLY BUSINESS RULE SAFETY LAYER
        # ====================================
        final_decision = self._apply_business_rules(
            llm_decision,
            order,
            product,
            customer,
            ticket
        )
        
        logger.info(f"✅ Final Decision: {final_decision['action']}")
        
        return final_decision

    def _apply_business_rules(
        self,
        llm_decision: Dict[str, Any],
        order: Dict[str, Any],
        product: Optional[Dict[str, Any]],
        customer: Optional[Dict[str, Any]],
        ticket: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply business rule validation to LLM decision.
        
        BUSINESS RULES (OVERRIDE LLM IF VIOLATED):
        1. Cannot refund if already refunded
        2. Cannot cancel if already shipped
        3. Must refund if item is damaged/wrong
        4. Must warranty if defective but outside return window
        5. VIP customers get priority
        
        Args:
            llm_decision: Initial LLM decision
            order: Order data
            product: Product data
            customer: Customer data
            ticket: Support ticket
        
        Returns:
            Final validated decision
        """
        action = llm_decision.get("action", "clarify")
        confidence = llm_decision.get("confidence", 0.5)
        reason = llm_decision.get("reason", "")
        
        ticket_text = (ticket.get("subject", "") + " " + ticket.get("body", "")).lower()
        
        # ========================================
        # BUSINESS RULE 1: Refund Safety
        # ========================================
        if action == "refund":
            # Cannot refund if already refunded
            if order.get("refund_status") == "refunded":
                return {
                    "action": "clarify",
                    "confidence": 0.95,
                    "reason": "Safety Rule: Order already refunded"
                }
            
            # Cannot refund if never delivered
            if order.get("status") in ["pending", "processing", "shipped_not_delivered"]:
                return {
                    "action": "clarify",
                    "confidence": 0.8,
                    "reason": "Safety Rule: Order not yet delivered"
                }
            
            # Apply VIP override (boost confidence)
            if customer and customer.get("tier") == "vip":
                confidence = min(1.0, confidence + 0.1)
                reason = f"VIP Override: {reason}"
        
        # ========================================
        # BUSINESS RULE 2: Damage/Wrong Item Detection
        # ========================================
        if "damaged" in ticket_text or "broken" in ticket_text or "wrong" in ticket_text:
            # MUST offer refund if damaged or wrong
            if order.get("status") in ["delivered"]:
                return {
                    "action": "refund",
                    "confidence": 0.95,
                    "reason": "Safety Rule: Damaged/wrong item detected - immediate refund"
                }
        
        # ========================================
        # BUSINESS RULE 3: Cancel Safety
        # ========================================
        if action == "cancel":
            # Can only cancel if order is still processing
            if order.get("status") not in ["pending", "processing"]:
                return {
                    "action": "clarify",
                    "confidence": 0.85,
                    "reason": "Safety Rule: Cannot cancel - order already shipped/delivered"
                }
        
        # ========================================
        # BUSINESS RULE 4: Return Window Logic
        # ========================================
        if action in ["refund", "warranty"]:
            product = product or {}
            return_window = product.get("return_window_days", 30)
            
            try:
                today = datetime.now()
                delivery_date_str = order.get("delivery_date", "")
                
                if delivery_date_str:
                    delivery_date = datetime.strptime(delivery_date_str, "%Y-%m-%d")
                    days_since_delivery = (today - delivery_date).days
                    
                    # Within return window → prefer refund
                    if 0 <= days_since_delivery <= return_window:
                        if action == "warranty":
                            return {
                                "action": "refund",
                                "confidence": 0.9,
                                "reason": f"Safety Rule: Within {return_window}-day return window - upgrade to refund"
                            }
                    else:
                        # Outside return window → prefer warranty for defects
                        if action == "refund" and "defect" not in ticket_text and "broken" not in ticket_text:
                            return {
                                "action": "warranty",
                                "confidence": 0.85,
                                "reason": f"Safety Rule: Outside return window - downgrade to warranty"
                            }
            except Exception as e:
                logger.warning(f"⚠️ Date parsing error in business rules: {e}")
        
        # ========================================
        # BUSINESS RULE 5: Exchange Requests
        # ========================================
        if "exchange" in ticket_text:
            return {
                "action": "exchange",
                "confidence": 0.9,
                "reason": "Safety Rule: Exchange explicitly requested"
            }
        
        # ========================================
        # Return final decision
        # ========================================
        return {
            "action": action,
            "confidence": confidence,
            "reason": reason
        }
