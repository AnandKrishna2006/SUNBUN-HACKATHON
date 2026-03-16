from typing import TypedDict, Optional, Dict, List
from langchain_core.messages import BaseMessage


class State(TypedDict):

    session_id: str
    support_type: Optional[str]

    auth_verified: bool
    contact: Dict[str, Optional[str]]
    otp_attempts: int

    in_db: Optional[bool]
    customer_id: Optional[str]
    customer_name: Optional[str]
    location: Optional[str]
    site_id: Optional[str]
    has_proposals: Optional[bool]

    next_flow: Optional[str]

    issue_flag: Optional[bool]
    issue_text: Optional[str]
    action_text: Optional[str]
    metrics: Optional[Dict]

    service_resolved: Optional[bool]
    ticket_id: Optional[int]
    nps_score: Optional[int]
    free_text_feedback: Optional[str]

    issue_category: Optional[str]
    issue_description: Optional[str]
    photos: List[str]

    retry_auth: Optional[bool]
    system_details: Optional[Dict]
    installer_name: Optional[str]

    sales_choice: Optional[str]
    next_sales_step: Optional[str]
    sales_handoff: Optional[str]

    sales_profile: dict | None
    chosen_proposal_id: Optional[str]
    proposals: list | None

    assistant_message: Optional[str]
    last_user_input: Optional[str]

    messages: List[BaseMessage]