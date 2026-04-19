"""
Support Agent - Main orchestrator for customer support ticket processing

Workflow:
1. Extract entities from ticket
2. Build context (customer, order, product data)
3. Make decision using LLM-based policy engine
4. Execute appropriate action
5. Generate AI-powered reply
"""

from app.core.entity_extractor import extract_entities
from app.core.context_builder import ContextBuilder
from app.core.policy_engine import PolicyEngine
from app.core.reply_generator import get_reply_generator
from app.core.executor import execute
from app.core.logger import log
from app.core.dlq import push_to_dlq


class SupportAgent:
    """Main support agent orchestrator."""

    def __init__(self):
        """Initialize agent with core components."""
        self.ctx = ContextBuilder()
        self.policy = PolicyEngine()
        self.reply_gen = get_reply_generator()

    def process(self, ticket):
        """
        Process a support ticket end-to-end.
        
        Args:
            ticket: Support ticket dict
        
        Returns:
            Result dict with context and decision
        """
        tid = ticket.get("ticket_id", "Unknown")

        print(f"\n🚀 Processing Ticket: {tid}")

        try:
            # ✅ STEP 1: ENTITY EXTRACTION
            entities = extract_entities(ticket)
            print(f"🔍 Entities: {entities}")

            # ✅ STEP 2: CONTEXT BUILDING
            context = self.ctx.build(ticket, entities)
            print(f"📦 Context: {context}")

            # ✅ Get order safely
            order = context.get("order")

            # ✅ STEP 3: LLM-BASED POLICY DECISION
            decision = self.policy.evaluate(context, ticket)
            print(f"🧠 LLM Decision: {decision['action']} (confidence: {decision['confidence']:.2f})")

            confidence = decision.get("confidence", 0.5)
            
            # ✅ Log decision
            log(tid, "policy_decision", "success", decision)

            # ✅ STEP 4: LOW CONFIDENCE ESCALATION
            if confidence < 0.6:
                reply_msg = self._generate_reply(ticket, context, decision)
                execute("escalate", {
                    "ticket_id": tid,
                    "summary": "Low confidence decision",
                    "priority": "medium"
                })
                print(f"⚠️ Escalated (low confidence: {confidence:.2f})")
                
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

            # ✅ STEP 5: ACTION HANDLING
            action = decision.get("action")

            # ==================================================
            # ⚠️ SAFETY: MISSING ORDER
            # ==================================================
            if not order:
                reply_msg = "Please provide a valid order ID so we can assist you."
                execute("send_reply", {
                    "ticket_id": tid,
                    "message": reply_msg
                })
                print("❌ Missing order - request clarification")
                
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

            # ==================================================
            # ✅ REFUND FLOW
            # ==================================================
            if action == "refund":
                reply_msg = self._handle_refund(ticket, context, decision, tid, order)
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

            # ==================================================
            # 🔄 EXCHANGE FLOW
            # ==================================================
            elif action == "exchange":
                reply_msg = self._generate_reply(ticket, context, decision)
                execute("send_reply", {
                    "ticket_id": tid,
                    "message": reply_msg
                })
                print("🔄 Exchange initiated")
                
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

            # ==================================================
            # ⚠️ WARRANTY FLOW
            # ==================================================
            elif action == "warranty":
                reply_msg = self._handle_warranty(ticket, context, decision, tid)
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

            # ==================================================
            # ❌ CANCEL FLOW
            # ==================================================
            elif action == "cancel":
                reply_msg = self._generate_reply(ticket, context, decision)
                execute("send_reply", {
                    "ticket_id": tid,
                    "message": reply_msg
                })
                print("✅ Order cancelled")
                
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

            # ==================================================
            # ❓ CLARIFICATION FLOW (DEFAULT)
            # ==================================================
            else:
                reply_msg = self._generate_reply(ticket, context, decision)
                execute("send_reply", {
                    "ticket_id": tid,
                    "message": reply_msg
                })
                print("❓ Clarification requested")
                
                return {
                    "context": context,
                    "decision": decision,
                    "reply": reply_msg
                }

        # ==================================================
        # ❌ ERROR HANDLING
        # ==================================================
        except Exception as e:
            log(tid, "error", "fail", str(e))
            push_to_dlq(ticket, str(e))
            print(f"❌ Failed → moved to DLQ: {e}")
            
            return {
                "context": {},
                "decision": {"action": "error", "reason": str(e)},
                "reply": "An error occurred processing your ticket. Our team has been notified."
            }

    def _handle_refund(self, ticket, context, decision, tid, order):
        """
        Handle refund action.
        
        Args:
            ticket: Support ticket
            context: Customer context
            decision: LLM decision
            tid: Ticket ID
            order: Order data
        
        Returns:
            Reply message
        """
        # ✅ SAFETY CHECK: Already refunded
        if order.get("refund_status") == "refunded":
            reply_msg = "Your order has already been refunded. Please check your account for the credit."
            execute("send_reply", {
                "ticket_id": tid,
                "message": reply_msg
            })
            print("❌ Already refunded - no duplicate")
            return reply_msg

        # ✅ Check eligibility
        try:
            eligibility = execute(
                "check_refund_eligibility",
                {"order_id": order.get("order_id", "N/A")}
            )
            
            if not eligibility or eligibility.get("eligible") is False:
                reply_msg = "Your order is not eligible for a refund at this time. Please contact support for more details."
                execute("send_reply", {
                    "ticket_id": tid,
                    "message": reply_msg
                })
                print("❌ Refund not eligible")
                return reply_msg
        except Exception as e:
            print(f"⚠️ Eligibility check failed: {e}")
        
        # ✅ Process refund
        try:
            execute("issue_refund", {
                "order_id": order.get("order_id", "N/A"),
                "amount": order.get("amount", 0)
            })
            
            reply_msg = self._generate_reply(ticket, context, decision)
            
            execute("send_reply", {
                "ticket_id": tid,
                "message": reply_msg
            })
            
            print("✅ Refund completed successfully")
            return reply_msg
            
        except Exception as e:
            print(f"❌ Refund execution failed: {e}")
            reply_msg = "We encountered an issue processing your refund. Our team will contact you shortly."
            return reply_msg

    def _handle_warranty(self, ticket, context, decision, tid):
        """
        Handle warranty action.
        
        Args:
            ticket: Support ticket
            context: Customer context
            decision: LLM decision
            tid: Ticket ID
        
        Returns:
            Reply message
        """
        product = context.get("product")
        
        if not product:
            execute("escalate", {
                "ticket_id": tid,
                "summary": "Missing product info for warranty",
                "priority": "high"
            })
            print("⚠️ Warranty escalated (no product)")
            reply_msg = "We need to verify your product information. Our team will follow up shortly."
        else:
            try:
                execute("search_knowledge_base", {
                    "query": "warranty policy"
                })
            except:
                pass
            
            execute("escalate", {
                "ticket_id": tid,
                "summary": "Warranty issue",
                "priority": "high"
            })
            
            print("⚠️ Warranty escalated to support team")
            reply_msg = self._generate_reply(ticket, context, decision)
        
        execute("send_reply", {
            "ticket_id": tid,
            "message": reply_msg
        })
        
        return reply_msg

    def _generate_reply(self, ticket, context, decision):
        """
        Generate AI-powered customer reply.
        
        Args:
            ticket: Support ticket
            context: Customer context
            decision: LLM decision
        
        Returns:
            Generated reply message
        """
        try:
            return self.reply_gen.generate_reply(ticket, context, decision)
        except Exception as e:
            print(f"⚠️ Reply generation failed: {e}")
            # Fallback to action-based templates
            action = decision.get("action", "clarify")
            templates = {
                "refund": "We've processed your refund. You'll see it within 3-5 business days.",
                "warranty": "We're initiating a warranty claim for your product.",
                "cancel": "Your order has been cancelled successfully.",
                "exchange": "We've started an exchange for your item.",
                "clarify": "Could you provide more details so we can better assist you?"
            }
            return templates.get(action, templates["clarify"])
