from langgraph.graph import StateGraph, END
from state import State

# Import ALL your existing functions (unchanged)
from graph import (
    entry_node,
    auth_collect_contact,
    auth_send_otp,
    auth_verify_otp,
    customer_lookup_node,
    support_router_node,

    service_status_node,
    service_resolution_router_node,
    service_nps_and_close_node,
    service_issue_capture_node,
    service_ticket_create_node,
    service_identity_not_found_node,
    service_external_system_capture_node,
    service_external_ticket_create_node,

    sales_existing_greeting_node,
    sales_review_old_proposals_node,
    sales_existing_proposal_select_node,
    sales_proposal_confirmation_node,
    sales_info_capture_node,
    sales_segment_node,
    sales_preference_node,
    sales_backend_generate_node,
    sales_show_generated_node,
)
import state


def build_graph():

    workflow = StateGraph(State)

    # ----------------------------
    # Add ALL Nodes (unchanged)
    # ----------------------------

    workflow.add_node("entry", entry_node)
    workflow.add_node("auth_collect", auth_collect_contact)
    workflow.add_node("auth_send", auth_send_otp)
    workflow.add_node("auth_verify", auth_verify_otp)
    workflow.add_node("customer_lookup", customer_lookup_node)
    workflow.add_node("support_router", support_router_node)

    # Service Nodes
    workflow.add_node("service_status", service_status_node)
    workflow.add_node("service_resolution", service_resolution_router_node)
    workflow.add_node("service_nps", service_nps_and_close_node)
    workflow.add_node("service_issue_capture", service_issue_capture_node)
    workflow.add_node("service_ticket", service_ticket_create_node)
    workflow.add_node("service_identity_not_found", service_identity_not_found_node)
    workflow.add_node("service_external_capture", service_external_system_capture_node)
    workflow.add_node("service_external_ticket", service_external_ticket_create_node)

    # Sales Nodes
    workflow.add_node("sales_existing_greeting", sales_existing_greeting_node)
    workflow.add_node("sales_review_old", sales_review_old_proposals_node)
    workflow.add_node("sales_existing_select", sales_existing_proposal_select_node)
    workflow.add_node("sales_confirm", sales_proposal_confirmation_node)
    workflow.add_node("sales_info", sales_info_capture_node)
    workflow.add_node("sales_segment", sales_segment_node)
    
    workflow.add_node("sales_preference", sales_preference_node)
    workflow.add_node("sales_generate", sales_backend_generate_node)
    workflow.add_node("sales_show", sales_show_generated_node)

    # ----------------------------
    # Linear Auth Flow
    # ----------------------------

    workflow.set_entry_point("entry")

    workflow.add_edge("entry", "auth_collect")
    workflow.add_edge("auth_collect", "auth_send")
    workflow.add_edge("auth_send", "auth_verify")
    workflow.add_edge("auth_verify", "customer_lookup")
    workflow.add_edge("customer_lookup", "support_router")
    

    # ----------------------------
    # Conditional Routing
    # ----------------------------

    def route_support(state: State):
        next_flow = state.get("next_flow")
        if next_flow is None:
            return "service_existing"  # or any safe default, or loop back
        return next_flow
    workflow.add_conditional_edges(
    "support_router",
    route_support,
    {
        "service_existing": "service_status",
        "service_new": "service_identity_not_found",
        "sales_existing": "sales_existing_greeting",
        "sales_new": "sales_info",
        None: END,  # handles invalid/missing input gracefully
    },
)
  

    # ----------------------------
    # Service Existing Flow
    # ----------------------------

    workflow.add_edge("service_status", "service_resolution")

    def route_service_resolution(state: State):
        if state["service_resolved"]:
            return "happy"
        else:
            return "not_happy"

    workflow.add_conditional_edges(
        "service_resolution",
        route_service_resolution,
        {
            "happy": "service_nps",
            "not_happy": "service_issue_capture",
        },
    )

    workflow.add_edge("service_issue_capture", "service_ticket")
    workflow.add_edge("service_ticket", END)
    workflow.add_edge("service_nps", END)

    # ----------------------------
    # Service New Flow
    # ----------------------------

    def route_retry(state: State):
        if state["retry_auth"]:
            return "retry"
        else:
            return "continue"

    workflow.add_conditional_edges(
        "service_identity_not_found",
        route_retry,
        {
            "retry": "auth_collect",
            "continue": "service_external_capture",
        },
    )

    workflow.add_edge("service_external_capture", "service_external_ticket")
    workflow.add_edge("service_external_ticket", END)

    # ----------------------------
    # Sales Existing Flow
    # ----------------------------

    def route_sales_choice(state: State):
        return state.get("sales_choice")

    workflow.add_conditional_edges(
        "sales_existing_greeting",
        route_sales_choice,
        {
            "review_old": "sales_review_old",
            "create_new": "sales_info",
        },
    )

    workflow.add_edge("sales_review_old", "sales_existing_select")

    def route_existing_select(state: State):
        return state.get("next_sales_step")

    workflow.add_conditional_edges(
        "sales_existing_select",
        route_existing_select,
        {
            "confirmation": "sales_confirm",
            "new_proposals": "sales_info",
        },
    )

    workflow.add_edge("sales_confirm", END)

    # ----------------------------
    # Sales New Proposal Flow
    # ----------------------------

    workflow.add_edge("sales_info", "sales_segment")
    workflow.add_edge("sales_segment", "sales_preference")
    workflow.add_edge("sales_preference", "sales_generate")
    workflow.add_edge("sales_generate", "sales_show")
    workflow.add_edge("sales_show", END)

    return workflow.compile()