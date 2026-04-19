import streamlit as st
import json
import os
from datetime import datetime
from app.agents.support_agent import SupportAgent

# Set page config
st.set_page_config(
    page_title="ShopWave - AI Support Agent",
    page_icon="🚀",
    layout="wide"
)

# Initialize agent and ticket state
@st.cache_resource
def init_agent():
    return SupportAgent()

agent = init_agent()

@st.cache_data
def load_ticket_data():
    try:
        with open("app/data/tickets.json", "r", encoding="utf-8") as file:
            tickets = json.load(file)
            if isinstance(tickets, dict):
                return [tickets]
            return tickets
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

if "tickets_data" not in st.session_state:
    st.session_state.tickets_data = load_ticket_data()

if "last_result" not in st.session_state:
    st.session_state.last_result = None

FEATURE_LIST = [
    "AI-driven ticket classification",
    "Context-aware decisioning",
    "Business rule safety layer",
    "Refund / warranty / exchange workflows",
    "Low-confidence escalation handling",
    "Streamlit dashboard and analytics",
    "Audit logs and debug view",
    "Future-ready Gemini integration"
]

SYSTEM_STATUS = {
    "LLM API Key": bool(os.getenv("GEMINI_API_KEY")),
    "Streamlit Loaded": True,
    "Tickets Loaded": len(st.session_state.tickets_data) > 0,
    "Agent Ready": agent is not None
}

def main():
    st.title("🚀 ShopWave Autonomous Support Agent")
    st.markdown("**AI-Powered Customer Support Automation System**")

    with st.sidebar:
        st.header("Navigation")
        page = st.radio("Choose a page:", ["Dashboard", "Process Tickets", "View Logs", "Analytics", "Features"])

        st.divider()
        st.subheader("System Status")
        for name, status in SYSTEM_STATUS.items():
            icon = "✅" if status else "⚠️"
            st.write(f"{icon} {name}")

        st.markdown("---")
        st.write("**Quick actions**")
        if st.button("Reload tickets"):
            st.session_state.tickets_data = load_ticket_data()
            st.experimental_rerun()

    if page == "Dashboard":
        show_dashboard()
    elif page == "Process Tickets":
        show_process_tickets()
    elif page == "View Logs":
        show_logs()
    elif page == "Analytics":
        show_analytics()
    elif page == "Features":
        show_features()

def show_dashboard():
    st.header("📊 Dashboard")

    tickets_data = st.session_state.tickets_data
    total = len(tickets_data)
    processed = len([t for t in tickets_data if t.get('status') == 'processed'])
    pending = len([t for t in tickets_data if t.get('status') != 'processed'])
    escalated = len([t for t in tickets_data if t.get('escalated', False)])
    success_rate = f"{(processed / total * 100):.0f}%" if total else "0%"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Tickets", total)
    col2.metric("Processed", processed)
    col3.metric("Pending", pending)
    col4.metric("Escalated", escalated)

    st.markdown("---")
    st.subheader("Feature Snapshot")
    feature_cols = st.columns(4)
    for idx, feature in enumerate(FEATURE_LIST[:4]):
        feature_cols[idx].info(feature)

    st.markdown("---")
    st.subheader("Recent Tickets")
    recent_tickets = tickets_data[-6:]

    for ticket in reversed(recent_tickets):
        ticket_title = f"🎫 {ticket.get('ticket_id', 'N/A')} - {ticket.get('subject', 'No subject')}"
        with st.expander(ticket_title, expanded=False):
            st.write(f"**Status:** {ticket.get('status', 'Unknown')}")
            st.write(f"**Customer:** {ticket.get('customer', {}).get('name', ticket.get('customer_name', 'Unknown'))}")
            st.write(f"**Priority:** {ticket.get('priority', 'Normal')}")
            if ticket.get('decision'):
                st.write(f"**Decision:** {ticket['decision'].get('action', 'N/A')}")
                st.write(f"**Confidence:** {ticket['decision'].get('confidence', 0):.2f}")
            st.write(f"**Order ID:** {ticket.get('order_id', ticket.get('context', {}).get('order', {}).get('order_id', 'N/A'))}")
            st.write(f"**Created:** {ticket.get('created_at', 'Unknown')}")

    st.markdown("---")
    st.subheader("Agent Health")
    st.write("The ShopWave agent is configured to process tickets using Gemini and a business-rule safety layer.")
    st.write("Use the Process Tickets page to run workflows and inspect decisions in real time.")

def show_process_tickets():
    st.header("🎯 Process Tickets")

    tickets_data = st.session_state.tickets_data
    pending_tickets = [t for t in tickets_data if t.get('status') != 'processed']

    if not pending_tickets:
        st.success("All tickets have been processed!")
        return

    st.info("Select tickets below and click the button to process with the ShopWave agent.")
    selected_tickets = st.multiselect(
        "Select tickets to process:",
        options=[f"{t['ticket_id']} - {t.get('subject', 'No subject')[:50]}" for t in pending_tickets],
        default=[]
    )

    col1, col2 = st.columns([2, 1])
    with col1:
        if st.button("🚀 Process Selected Tickets", type="primary"):
            if not selected_tickets:
                st.warning("Please select at least one ticket to process.")
            else:
                process_selected_tickets(selected_tickets)

    with col2:
        if st.button("⚡ Process All Pending", type="secondary"):
            all_ticket_ids = [f"{t['ticket_id']} - {t.get('subject', 'No subject')[:50]}" for t in pending_tickets]
            process_selected_tickets(all_ticket_ids)

    st.markdown("---")
    st.subheader("Pending Ticket Queue")
    if pending_tickets:
        ticket_rows = []
        for ticket in pending_tickets:
            ticket_rows.append({
                "Ticket ID": ticket.get('ticket_id', 'N/A'),
                "Subject": ticket.get('subject', 'No subject'),
                "Status": ticket.get('status', 'Pending'),
                "Order ID": ticket.get('order_id', 'N/A'),
                "Priority": ticket.get('priority', 'Normal')
            })
        st.dataframe(ticket_rows, use_container_width=True)

    if st.session_state.last_result:
        st.markdown("---")
        st.subheader("Last Processed Ticket")
        show_result_card(st.session_state.last_result)

def load_logs():
    try:
        with open('logs/logs.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def show_logs():
    st.header("📝 System Logs")

    logs = load_logs()
    if not logs:
        st.warning("No logs found.")
        return

    col1, col2 = st.columns(2)
    with col1:
        log_level = st.selectbox("Filter by level:", ["All", "INFO", "WARNING", "ERROR"])
    with col2:
        search_term = st.text_input("Search logs:")

    filtered_logs = logs
    if log_level != "All":
        filtered_logs = [log for log in logs if log.get('status', '').upper() == log_level]

    if search_term:
        filtered_logs = [log for log in filtered_logs if search_term.lower() in json.dumps(log).lower()]

    st.write(f"Showing {len(filtered_logs)} log entries")
    for log in filtered_logs[-50:]:
        status = log.get('status', 'UNKNOWN').upper()
        timestamp = log.get('timestamp', 'Unknown')
        ticket_id = log.get('ticket_id', 'Unknown')
        data = json.dumps(log.get('data', {}), indent=2)
        with st.expander(f"{timestamp} - {ticket_id} - {status}"):
            st.write(f"**Action:** {log.get('action', 'Unknown')}")
            st.write(f"**Status:** {status}")
            st.code(data, language='json')

def show_analytics():
    st.header("📈 Analytics")

    tickets_data = st.session_state.tickets_data
    processed_tickets = [t for t in tickets_data if t.get('status') == 'processed' and 'decision' in t]

    if not processed_tickets:
        st.info("No processed tickets available for analytics.")
        return

    actions = {}
    confidences = []
    for ticket in processed_tickets:
        decision = ticket.get('decision', {})
        action = decision.get('action', 'unknown')
        actions[action] = actions.get(action, 0) + 1
        confidences.append(decision.get('confidence', 0))

    col1, col2, col3 = st.columns(3)
    col1.metric("Processed", len(processed_tickets))
    col2.metric("Avg Confidence", f"{(sum(confidences) / len(confidences)):.2f}")
    col3.metric("High Confidence (>0.8)", len([c for c in confidences if c >= 0.8]))

    st.subheader("Action Distribution")
    st.bar_chart(actions)

    st.subheader("Confidence Trend")
    st.line_chart(confidences)

    st.markdown("---")
    st.subheader("Processed Ticket Summary")
    st.dataframe([
        {
            "Ticket ID": t.get('ticket_id', 'N/A'),
            "Action": t.get('decision', {}).get('action', 'N/A'),
            "Confidence": t.get('decision', {}).get('confidence', 0),
            "Customer": t.get('context', {}).get('customer', {}).get('name', 'Unknown'),
        }
        for t in processed_tickets
    ], use_container_width=True)

def process_selected_tickets(selected_ticket_ids):
    tickets_data = st.session_state.tickets_data
    pending_tickets = [t for t in tickets_data if t.get('status') != 'processed']
    selected = [next(t for t in pending_tickets if t['ticket_id'] == ticket_id.split(' - ')[0]) for ticket_id in selected_ticket_ids]

    progress_bar = st.progress(0)
    status_text = st.empty()
    processed_results = []

    for i, ticket in enumerate(selected):
        ticket_id = ticket.get('ticket_id', 'Unknown')
        status_text.text(f"Processing {ticket_id}...")
        progress_bar.progress((i + 1) / len(selected))

        try:
            result = agent.process(ticket)
            result["ticket_id"] = ticket_id
            result["processed_at"] = datetime.now().isoformat()
            ticket['status'] = 'processed'
            ticket['processed_at'] = result['processed_at']
            ticket['decision'] = result.get('decision', {})
            ticket['context'] = result.get('context', {})
            ticket['reply'] = result.get('reply', {})
            processed_results.append(result)
            st.session_state.last_result = result
        except Exception as e:
            st.error(f"Error processing {ticket_id}: {str(e)}")
            ticket['status'] = 'error'
            ticket['error'] = str(e)

    progress_bar.empty()
    status_text.empty()
    st.success(f"✅ Processed {len(processed_results)} tickets successfully!")

    for result in processed_results:
        show_result_card(result)


def show_result_card(result):
    decision = result.get('decision', {})
    context = result.get('context', {})
    reply = result.get('reply', {})

    with st.expander(f"📋 {result.get('ticket_id', 'Unknown')} - {decision.get('action', 'unknown').upper()}"):
        st.write(f"**Action:** {decision.get('action', 'Unknown')}")
        st.write(f"**Confidence:** {decision.get('confidence', 0):.2f}")
        st.write(f"**Reason:** {decision.get('reason', 'Unknown')}")
        if reply:
            if isinstance(reply, dict):
                st.write(f"**Response:** {reply.get('message', str(reply))}")
            else:
                st.write(f"**Response:** {reply}")
        if context:
            st.write(f"**Order ID:** {context.get('order', {}).get('order_id', 'N/A')}")
            st.write(f"**Amount:** ${context.get('order', {}).get('amount', 0)}")
            st.write(f"**Customer:** {context.get('customer', {}).get('name', 'Unknown')}")


def show_features():
    st.header("✨ Feature Overview")
    st.markdown("ShopWave unifies AI decision making with business rules, ticket routing, and analytics in one web UI.")
    for feature in FEATURE_LIST:
        st.write(f"- {feature}")

    st.markdown("---")
    st.subheader("What you can do from this UI")
    st.write("1. Inspect ticket queue and pending requests")
    st.write("2. Run support workflows for selected or all tickets")
    st.write("3. Review agent decisions and generated replies")
    st.write("4. Monitor system logs and action history")
    st.write("5. Explore analytics for processed tickets")


if __name__ == "__main__":
    main()