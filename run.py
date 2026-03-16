import uuid
from agent_workflow import build_graph
from state import State


def create_initial_state() -> State:
    return {
        "session_id": str(uuid.uuid4()),
        "support_type": None,

        "auth_verified": False,
        "contact": {"email": None, "phone": None},
        "otp_attempts": 0,

        "in_db": None,
        "customer_id": None,
        "customer_name": None,
        "location": None,
        "site_id": None,
        "has_proposals": None,

        "next_flow": None,

        "issue_flag": None,
        "issue_text": None,
        "action_text": None,
        "metrics": None,

        "service_resolved": None,
        "nps_score": None,
        "free_text_feedback": None,

        "issue_category": None,
        "issue_description": None,
        "ticket_id": None,

        "retry_auth": None,
        "system_details": None,
        "installer_name": None,

        "sales_choice": None,
        "next_sales_step": None,
        "sales_profile": None,
        "proposals": None,
        "assistant_message": None,
        "last_user_input": None,
        "messages": [],
        "photos": [],
    }


def main():
    graph = build_graph()
    state = create_initial_state()
    graph.invoke(state)


if __name__ == "__main__":
    main()