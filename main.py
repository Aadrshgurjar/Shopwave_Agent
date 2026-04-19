

import json
import asyncio
import time
from app.agents.support_agent import SupportAgent
from app.agents.formatter_agent import print_clean_output



# Initialize agent
agent = SupportAgent()


async def run_ticket(ticket: dict) -> None:
    """
    Process a single support ticket asynchronously.
    
    Args:
        ticket: Support ticket dict
    """
    try:
        start_time = time.time()

        # Process ticket with agent
        result = agent.process(ticket)

        end_time = time.time()
        execution_time = end_time - start_time

        # Extract required fields safely
        tid = ticket.get("ticket_id", "N/A")
        context = result.get("context", {})
        decision = result.get("decision", {})
        reply = result.get("reply", None)

        # Print formatted output
        print_clean_output(tid, context, decision, execution_time, reply)

    except Exception as e:
        print(f"❌ Error processing ticket {ticket.get('ticket_id', 'Unknown')}: {e}")


async def load_tickets(file_path: str) -> list:
    """
    Load tickets from a JSON file.
    
    Args:
        file_path: Path to tickets JSON file
    
    Returns:
        List of ticket dicts
    """
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            tickets = json.load(file)
            if isinstance(tickets, dict):
                # Handle case where JSON is a single ticket
                return [tickets]
            return tickets
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return []
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON format in {file_path}")
        return []


async def main() -> None:
    """
    Main entry point for running the support agent.
    """
    print("=" * 60)
    print("🚀 ShopWave Autonomous Support Agent (AI-Powered)")
    print("=" * 60)
    print("📌 Using Gemini LLM with Business Rule Safety Layer")
    print()

    tickets = await load_tickets("app/data/tickets.json")

    if not tickets:
        print("⚠️ No tickets to process.")
        return

    print(f"📊 Processing {len(tickets)} ticket(s)...\n")

    # Run all tickets concurrently
    await asyncio.gather(*(run_ticket(ticket) for ticket in tickets))

    print("=" * 60)
    print("✅ All tickets processed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
