from app.tools import read_tools, write_tools
from app.core.retry_handler import retry_tool

TOOLS = {
    "get_order": read_tools.get_order,
    "get_customer": read_tools.get_customer,
    "get_product": read_tools.get_product,
    "check_refund_eligibility": read_tools.check_refund_eligibility,
    "search_knowledge_base": read_tools.search_knowledge_base,
    "issue_refund": write_tools.issue_refund,
    "send_reply": write_tools.send_reply,
    "escalate": write_tools.escalate
}

@retry_tool()
def execute(tool, params):
    result = TOOLS[tool](**params)

    if result is None or (isinstance(result, dict) and result.get("malformed")):
        raise Exception("Invalid tool response")

    return result