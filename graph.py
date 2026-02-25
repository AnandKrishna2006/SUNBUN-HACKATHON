from requests import options

from state import State
import csv
import time

def entry_node(state: State):
    print("\n--- SunBun Assistant ---")


    print("Welcome to SunBun ☀️")
    print("How can we help you today?\n")

    print("1. Sales Support – I’m interested in buying or upgrading a system")
    print("2. Service Support – I need help with an existing system")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            state["support_type"] = "sales"
            break
        elif choice == "2":
            state["support_type"] = "service"
            break
        else:
            print("Invalid input. Please enter 1 or 2.")

    return state

def auth_collect_contact(state: State) -> State:
    print("\n--- Authentication ---")
    print("Please continue with either your registered email or phone number.")
    print("1. Use email")
    print("2. Use phone")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            email = input("Enter your email address: ").strip()
            state["contact"]["email"] = email
            state["contact"]["phone"] = None
            state["auth_verified"] = False
            state["otp_attempts"] = 0
            break

        elif choice == "2":
            phone = input("Enter your mobile number: ").strip()
            state["contact"]["phone"] = phone
            state["contact"]["email"] = None
            state["auth_verified"] = False
            state["otp_attempts"] = 0
            break

        else:
            print("Invalid input. Please try again.")

    return state
def auth_send_otp(state: State) -> State:
    if state["contact"]["email"]:
        channel = "email"
    else:
        channel = "SMS"

    print(f"\nWe’re sending you a one-time code.")
    print(f"Please check your {channel} and enter the code here.")

    return state
def auth_verify_otp(state: State) -> State:
    if state["contact"]["email"]:
        otp_file = "data/email_otp.csv"
        key_field = "email"
        identifier = state["contact"]["email"]
    else:
        otp_file = "data/sms_otp.csv"
        key_field = "phone"
        identifier = state["contact"]["phone"]

    while state["otp_attempts"] < 3:
        entered_otp = input("Enter the 6-digit code you received: ").strip()
        state["otp_attempts"] += 1

        with open(otp_file, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row[key_field] == identifier and row["otp"] == entered_otp:
                    state["auth_verified"] = True
                    print("OTP verified successfully.")
                    return state

        if state["otp_attempts"] < 3:
            print("That code doesn’t look right. Please try again.")

    print("\nWe couldn’t verify your identity right now.")
    print("1. Retry authentication")
    print("2. Exit")

    choice = input("Enter 1 or 2: ").strip()
    if choice == "1":
        state["otp_attempts"] = 0
        state = auth_collect_contact(state)
        state = auth_send_otp(state)
        return auth_verify_otp(state)
    else:
        state["auth_verified"] = False
        return state

def customer_lookup_node(state: State) -> State:
    # Guard: only lookup after successful auth
    if not state["auth_verified"]:
        return state

    email = state["contact"].get("email")
    phone = state["contact"].get("phone")

    with open("data/customers.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (email and row["email"] == email) or (phone and row["phone"] == phone):
                state["in_db"] = True
                state["customer_id"] = row["customer_id"]
                state["customer_name"] = row["name"]
                state["location"] = row["location"]
                state["site_id"] = row["site_id"]
                state["has_proposals"] = row["has_proposals"].strip().lower() == "true"

                print(
                    f"\nHi {state['customer_name']} from {state['location']}, "
                    "welcome back to SunBun."
                )
                return state

    # No match found
    state["in_db"] = False
    state["customer_id"] = None
    state["customer_name"] = None
    state["location"] = None
    state["site_id"] = None
    state["has_proposals"] = None

    print(
        "\nWe couldn’t find a system in our records matching this email/phone."
    )

    return state

def support_router_node(state: State) -> State:
  
    if state.get("in_db") is None:
        return state

    if state["support_type"] == "service":
        if state["in_db"]:
            state["next_flow"] = "service_existing"
            print("\nRouting to Service Support (existing customer).")
        else:
            state["next_flow"] = "service_new"
            print("\nRouting to Service Support (non-SunBun system).")

    elif state["support_type"] == "sales":
        if state["in_db"]:
            state["next_flow"] = "sales_existing"
            print("\nRouting to Sales Support (existing customer).")
        else:
            state["next_flow"] = "sales_new"
            print("\nRouting to Sales Support (new prospect).")

    return state

def service_status_node(state: State) -> State:
    # Run only for existing service customers
    if state.get("next_flow") != "service_existing":
        return state

    print("\nLet me quickly check the current status of your solar system...")

    site_id = str(state.get("site_id"))

    # -------------------------------
    # STEP 1: Read site issue status
    # -------------------------------
    with open("data/site_issues.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["site_id"] == site_id:
                state["issue_flag"] = row["issue_flag"] == "True"
                state["issue_text"] = row["issue_text"] or None
                state["action_text"] = row["recommended_action_text"] or None
                break
        else:
            state["issue_flag"] = False
            state["issue_text"] = None
            state["action_text"] = None

    if state["issue_flag"]:
        print("\nWe are currently seeing an issue on your system.")
        print(f"Issue: {state['issue_text']}")
        print(f"Recommended action: {state['action_text']}")
        return state   # 🔴 IMPORTANT: STOP here (NO metrics)

    total_production = 0
    total_cloudiness = 0
    total_performance = 0
    days = 0

    with open("data/weekly_metrics.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["site_id"] == site_id:
                total_production += float(row["production_kwh"])
                total_cloudiness += float(row["cloudiness_percentage"])
                total_performance += float(row["performance_score"])
                days += 1

    if days > 0:
        avg_cloudiness = total_cloudiness / days
        avg_performance = total_performance / days
    else:
        avg_cloudiness = 0
        avg_performance = 0

    state["metrics"] = {
        "total_production_kwh": total_production,
        "avg_cloudiness": avg_cloudiness,
        "avg_performance": avg_performance,
        "days": days
    }

    print("\nYour system does not show any active faults.")

    if avg_cloudiness > 40:
        print(
            "However, the last week has been unusually cloudy at your location, "
            "which is likely why production was lower than normal."
        )
    elif avg_performance >= 90:
        print(
            f"Your system appears to be performing normally. "
            f"Last week’s total production was {total_production:.1f} kWh."
        )
    else:
        print(
            "We see a slight underperformance trend, but nothing critical yet. "
            "We’ll continue monitoring it."
        )

    return state
from state import State

def service_resolution_router_node(state: State) -> State:
    if state.get("next_flow") != "service_existing":
        return state

    print("\nDoes this answer your question?")
    print("1. I’m happy with this explanation")
    print("2. I still need help")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            state["service_resolved"] = True
            
            break
        elif choice == "2":
            state["service_resolved"] = False
            print("\nSorry to hear that. Let’s understand the issue in more detail.")
            break
        else:
            print("Invalid input. Please enter 1 or 2.")

    return state

def service_nps_and_close_node(state: State) -> State:
    
    if not state.get("service_resolved"):
        return state

    print("\nGreat, we’ll log that your query has been resolved.")

    
    ticket_id = f"RES-{int(time.time())}"

    state["ticket_id"] = ticket_id

    print(f"Your reference ID is: {ticket_id}")

    
    while True:
        try:
            score = int(
                input(
                    "\nOn a scale of 1 to 10, how satisfied are you with the support you received just now? "
                ).strip()
            )
            if 1 <= score <= 10:
                state["nps_score"] = score
                break
            else:
                print("Please enter a number between 1 and 10.")
        except ValueError:
            print("Please enter a valid number.")

    feedback = input(
        "\nAnything else you’d like to share about your experience? (Press Enter to skip): "
    ).strip()

    state["free_text_feedback"] = feedback if feedback else None

    print("\nThank you. Your feedback helps us improve. Have a great day!")

    return state
from state import State

def service_issue_capture_node(state: State) -> State:
    
    if state.get("service_resolved") is not False:
        return state

    print("\nSorry to hear that. Let’s understand the issue in a bit more detail.")

    print("What type of issue are you facing?")
    print("1. Production Issue")
    print("2. System Not Working")
    print("3. Communication Loss")
    print("4. Battery Issue")
    print("5. Other")

    issue_map = {
        "1": "Production Issue",
        "2": "System Not Working",
        "3": "Communication Loss",
        "4": "Battery Issue",
        "5": "Other",
    }

    while True:
        choice = input("Enter option number: ").strip()
        if choice in issue_map:
            state["issue_category"] = issue_map[choice]
            break
        else:
            print("Invalid choice. Please try again.")

    state["issue_description"] = input(
        "Please describe the issue in your own words: "
    ).strip()

    return state

def service_ticket_create_node(state: State) -> State:
    # Run only if escalation path
    if state.get("service_resolved") is not False:
        return state

    ticket_id = int(time.time())
    state["ticket_id"] = ticket_id

    with open("data/service_tickets.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            ticket_id,
            state["customer_id"],
            state["site_id"],
            state["issue_category"],
            state["issue_description"],
            "Open",
            time.strftime("%Y-%m-%d"),
        ])

    print("\nYour service ticket has been created successfully.")
    print(f"Ticket number: {ticket_id}")
    print("Our support team will reach out to you shortly.")

    return state
from state import State

def service_identity_not_found_node(state: State) -> State:
    if state.get("next_flow") != "service_new":
        return state

    print("\nWe couldn’t find a system in our records matching this email/phone.")
    print(
        "If you are an existing SunBun customer, please make sure you’re using "
        "the same email or phone number that you used for your monitoring portal."
    )

    print("\nWould you like to try a different email/phone?")
    print("1. Try again")
    print("2. No, continue anyway")

    while True:
        choice = input("Enter 1 or 2: ").strip()
        if choice == "1":
            state["retry_auth"] = True
            break
        elif choice == "2":
            state["retry_auth"] = False
            break
        else:
            print("Invalid input.")

    return state

def service_external_system_capture_node(state: State) -> State:
    if state.get("retry_auth") is not False:
        return state

    print(
        "\nIt looks like we don’t have your system in our records. "
        "We can still help, but we’ll need a few details about your setup."
    )

    state["system_details"] = {
        "system_size_kwp": input("Approximate system size (kWp): ").strip(),
        "inverter": input("Inverter brand/model: ").strip(),
        "installation_year": input("Year of installation: ").strip(),
        "monitoring_active": input("Is online monitoring active? (Yes/No): ").strip(),
    }

    state["installer_name"] = input(
        "Who installed your system? (Name or 'Don't remember'): "
    ).strip()

    print("\nPlease tell us about the issue.")

    print("1. Production Issue")
    print("2. System Not Working")
    print("3. Communication Loss")
    print("4. Battery Failure")
    print("5. Inverter Failure")
    print("6. Other")

    issue_map = {
        "1": "Production Issue",
        "2": "System Not Working",
        "3": "Communication Loss",
        "4": "Battery Failure",
        "5": "Inverter Failure",
        "6": "Other",
    }

    while True:
        choice = input("Enter option number: ").strip()
        if choice in issue_map:
            state["issue_category"] = issue_map[choice]
            break
        else:
            print("Invalid choice.")

    state["issue_description"] = input("Describe the issue: ").strip()

    return state


def service_external_ticket_create_node(state: State) -> State:
    if state.get("retry_auth") is not False:
        return state

    ticket_id = int(time.time())
    state["ticket_id"] = ticket_id

    with open("data/service_tickets.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            ticket_id,
            "",   
            "",  
            state["issue_category"],
            state["issue_description"],
            "Open",
            time.strftime("%Y-%m-%d"),
        ])

    print("\nWe’ve created a ticket for you.")
    print(f"Ticket ID: {ticket_id}")
    print("Our team will contact you to discuss next steps.")

    return state
    from state import State



def sales_existing_greeting_node(state: State) -> State:
    # Run only for existing sales customers
    if state.get("next_flow") != "sales_existing":
        return state

    print(
        f"\nHi {state['customer_name']}, "
        "how can we help with your solar plans today?"
    )

    # Check if proposals exist
    if state.get("has_proposals"):
        print("\nWe see that we’ve previously shared one or more proposals with you.")
        print("1. Review old proposals")
        print("2. Create new proposals")

        while True:
            choice = input("Enter 1 or 2: ").strip()
            if choice == "1":
                state["sales_choice"] = "review_old"
                break
            elif choice == "2":
                state["sales_choice"] = "create_new"
                break
            else:
                print("Invalid input. Please enter 1 or 2.")
    else:
        # No proposals → directly go to new proposal flow later
        state["sales_choice"] = "create_new"

    return state
def sales_review_old_proposals_node(state: State) -> State:
    if state.get("sales_choice") != "review_old":
        return state

    print("\nHere are the proposals we’ve previously shared with you:")

    found = False

    with open("data/proposals.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["customer_id"] == state["customer_id"]:
                found = True
                print(
                    f"- {row['proposal_name']} "
                    f"(₹{row['approx_price']}, Status: {row['status']})"
                )

    if not found:
        print("No previous proposals found.")
        state["sales_choice"] = "create_new"

    return state

def sales_existing_proposal_select_node(state: State) -> State:
    # Run only after reviewing old proposals
    if state.get("sales_choice") != "review_old":
        return state

    print("\nWould you like to proceed with one of these proposals, or generate new options?")
    print("1. Proceed with selected proposal")
    print("2. Generate new options")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            # Proposal already selected in 6.2 UI
            state["next_sales_step"] = "confirmation"   # 6.4
            break

        elif choice == "2":
            state["next_sales_step"] = "new_proposals"  # 6.3
            break

        else:
            print("Invalid input. Please enter 1 or 2.")

    return state
def sales_proposal_confirmation_node(state: State) -> State:
    print("\n--- Proposal Confirmation ---")
    print("Thank you for choosing to proceed with the existing proposal.")

    inside_sales_available = False

    with open("data/agent_availability.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["department"].lower() == "sales" and row["is_online"] == "True":
                inside_sales_available = True
                break

    if inside_sales_available:
        print("\nA sales representative is available right now.")
        print("How would you like to continue?")
        print("1. Call")
        print("2. Chat")

        while True:
            choice = input("Enter 1 or 2: ").strip()
            if choice == "1":
                print("\nWe’ve scheduled a call with our sales team.")
                break
            elif choice == "2":
                print("\nConnecting you to a live chat...")
                break
            else:
                print("Invalid input.")
    else:
        print("\nOur sales team is currently unavailable.")
        print("We’ve logged your interest and will reach out shortly.")

    print("\nThank you for considering SunBun.")
    return state

def sales_info_capture_node(state: State) -> State:
    print("\n--- New Proposal: Basic Information ---")

    # Name (prefill if known)
    if state.get("customer_name"):
        name = input(
            f"Name [{state['customer_name']}]: "
        ).strip()
        state["sales_profile"] = {"name": name or state["customer_name"]}
    else:
        state["sales_profile"] = {
            "name": input("Your name: ").strip()
        }

    state["sales_profile"]["postal_code"] = input(
        "Postal code: "
    ).strip()
    state["sales_profile"]["city"] = input(
        "City: "
    ).strip()

    # Complement contact
    if state["contact"]["email"] is None:
        state["contact"]["email"] = input(
            "Email address: "
        ).strip()
    if state["contact"]["phone"] is None:
        state["contact"]["phone"] = input(
            "Phone number: "
        ).strip()

    return state
def sales_segment_node(state: State) -> State:
    print("\nCustomer type:")
    print("1. Residential")
    print("2. Commercial")
    print("3. Industrial")

    segment_map = {
        "1": "Residential",
        "2": "Commercial",
        "3": "Industrial",
    }

    while True:
        choice = input("Enter 1, 2, or 3: ").strip()
        if choice in segment_map:
            state["sales_profile"]["segment"] = segment_map[choice]
            break
        else:
            print("Invalid choice.")

    return state
def sales_demand_node(state: State) -> State:
    print("\nElectricity usage details:")

    state["sales_profile"]["monthly_bill"] = float(
        input("Average monthly electricity bill: ").strip()
    )

    state["sales_profile"]["expected_growth_pct"] = float(
        input("Expected % increase in usage in next few years: ").strip()
    )

    return state
def sales_preference_node(state: State) -> State:
    print("\nDesign preferences:")

    while True:
        options = input("How many options would you like to evaluate (1–3)? ").strip()
        if options in {"1", "2", "3"}:
            state["sales_profile"]["num_options"] = int(options)
            break
        else:
            print("Enter 1, 2, or 3.")

    print("\nDo you have brand preferences?")
    print("1. Yes")
    print("2. No (choose tier)")

    if input("Enter 1 or 2: ").strip() == "1":
        state["sales_profile"]["brand_preference"] = {
            "inverter": input("Preferred inverter brand (or leave blank): ").strip(),
            "module": input("Preferred module brand (or leave blank): ").strip(),
        }
        state["sales_profile"]["tier"] = None
    else:
        print("\nPreferred tier:")
        print("1. Premium")
        print("2. Standard")
        print("3. Budget")

        tier_map = {"1": "Premium", "2": "Standard", "3": "Budget"}
        while True:
            t = input("Enter 1, 2, or 3: ").strip()
            if t in tier_map:
                state["sales_profile"]["tier"] = tier_map[t]
                state["sales_profile"]["brand_preference"] = None
                break
            else:
                print("Invalid choice.")

    return state


def sales_backend_generate_node(state: State) -> State:
    print("\nBackend proposal generation in progress...")

    profile = state["sales_profile"]

    bill = profile["monthly_bill"]
    growth = profile["expected_growth_pct"]
    options = profile["num_options"]

    # Simple deterministic sizing formula
    base_kw = round(bill / 1500, 1)
    adjusted_kw = round(base_kw * (1 + growth / 100), 1)

    proposals = []

    for i in range(options):
        size = round(adjusted_kw + (i * 0.5), 1)

        if profile.get("tier"):
            tier = profile["tier"]
            inverter = f"{tier} Tier Inverter"
            module = f"{tier} Tier Module"
        else:
            inverter = profile["brand_preference"]["inverter"] or "Standard Inverter"
            module = profile["brand_preference"]["module"] or "Standard Module"

        estimated_savings = round(size * 12000)
        price_low = int(size * 55000)
        price_high = int(size * 65000)

        proposals.append({
            "size": size,
            "inverter": inverter,
            "module": module,
            "savings": estimated_savings,
            "price_range": f"₹{price_low} – ₹{price_high}",
            "link": f"https://solyield.com/proposal/{i+1}"
        })

    state["proposals"] = proposals
    return state
def sales_show_generated_node(state: State) -> State:
    proposals = state.get("proposals", [])

    print("\nHere are your customized solar proposals:\n")

    for idx, p in enumerate(proposals, start=1):
        print(f"Option {idx}")
        print(f"System Size: {p['size']} kW")
        print(f"Inverter: {p['inverter']}")
        print(f"Module: {p['module']}")
        print(f"Estimated Annual Savings: ₹{p['savings']}")
        print(f"Estimated Price Band: {p['price_range']}")
        print(f"View Full Proposal: {p['link']}")
        print("-" * 40)

    print("Our sales team will contact you to discuss the best option.")
    return state

from requests import options

from state import State
import csv
import time

def entry_node(state: State):
    print("\n--- SunBun Assistant ---")


    print("Welcome to SunBun ☀️")
    print("How can we help you today?\n")

    print("1. Sales Support – I’m interested in buying or upgrading a system")
    print("2. Service Support – I need help with an existing system")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            state["support_type"] = "sales"
            break
        elif choice == "2":
            state["support_type"] = "service"
            break
        else:
            print("Invalid input. Please enter 1 or 2.")

    return state

def auth_collect_contact(state: State) -> State:
    print("\n--- Authentication ---")
    print("Please continue with either your registered email or phone number.")
    print("1. Use email")
    print("2. Use phone")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            email = input("Enter your email address: ").strip()
            state["contact"]["email"] = email
            state["contact"]["phone"] = None
            state["auth_verified"] = False
            state["otp_attempts"] = 0
            break

        elif choice == "2":
            phone = input("Enter your mobile number: ").strip()
            state["contact"]["phone"] = phone
            state["contact"]["email"] = None
            state["auth_verified"] = False
            state["otp_attempts"] = 0
            break

        else:
            print("Invalid input. Please try again.")

    return state
def auth_send_otp(state: State) -> State:
    if state["contact"]["email"]:
        channel = "email"
    else:
        channel = "SMS"

    print(f"\nWe’re sending you a one-time code.")
    print(f"Please check your {channel} and enter the code here.")

    return state
def auth_verify_otp(state: State) -> State:
    if state["contact"]["email"]:
        otp_file = "data/email_otp.csv"
        key_field = "email"
        identifier = state["contact"]["email"]
    else:
        otp_file = "data/sms_otp.csv"
        key_field = "phone"
        identifier = state["contact"]["phone"]

    while state["otp_attempts"] < 3:
        entered_otp = input("Enter the 6-digit code you received: ").strip()
        state["otp_attempts"] += 1

        with open(otp_file, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row[key_field] == identifier and row["otp"] == entered_otp:
                    state["auth_verified"] = True
                    print("OTP verified successfully.")
                    return state

        if state["otp_attempts"] < 3:
            print("That code doesn’t look right. Please try again.")

    print("\nWe couldn’t verify your identity right now.")
    print("1. Retry authentication")
    print("2. Exit")

    choice = input("Enter 1 or 2: ").strip()
    if choice == "1":
        state["otp_attempts"] = 0
        state = auth_collect_contact(state)
        state = auth_send_otp(state)
        return auth_verify_otp(state)
    else:
        state["auth_verified"] = False
        return state

def customer_lookup_node(state: State) -> State:
    # Guard: only lookup after successful auth
    if not state["auth_verified"]:
        return state

    email = state["contact"].get("email")
    phone = state["contact"].get("phone")

    with open("data/customers.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (email and row["email"] == email) or (phone and row["phone"] == phone):
                state["in_db"] = True
                state["customer_id"] = row["customer_id"]
                state["customer_name"] = row["name"]
                state["location"] = row["location"]
                state["site_id"] = row["site_id"]
                state["has_proposals"] = row["has_proposals"].strip().lower() == "true"

                print(
                    f"\nHi {state['customer_name']} from {state['location']}, "
                    "welcome back to SunBun."
                )
                return state

    # No match found
    state["in_db"] = False
    state["customer_id"] = None
    state["customer_name"] = None
    state["location"] = None
    state["site_id"] = None
    state["has_proposals"] = None

    print(
        "\nWe couldn’t find a system in our records matching this email/phone."
    )

    return state

def support_router_node(state: State) -> State:
  
    if state.get("in_db") is None:
        return state

    if state["support_type"] == "service":
        if state["in_db"]:
            state["next_flow"] = "service_existing"
            print("\nRouting to Service Support (existing customer).")
        else:
            state["next_flow"] = "service_new"
            print("\nRouting to Service Support (non-SunBun system).")

    elif state["support_type"] == "sales":
        if state["in_db"]:
            state["next_flow"] = "sales_existing"
            print("\nRouting to Sales Support (existing customer).")
        else:
            state["next_flow"] = "sales_new"
            print("\nRouting to Sales Support (new prospect).")

    return state

def service_status_node(state: State) -> State:
    # Run only for existing service customers
    if state.get("next_flow") != "service_existing":
        return state

    print("\nLet me quickly check the current status of your solar system...")

    site_id = str(state.get("site_id"))

    # -------------------------------
    # STEP 1: Read site issue status
    # -------------------------------
    with open("data/site_issues.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["site_id"] == site_id:
                state["issue_flag"] = row["issue_flag"] == "True"
                state["issue_text"] = row["issue_text"] or None
                state["action_text"] = row["recommended_action_text"] or None
                break
        else:
            state["issue_flag"] = False
            state["issue_text"] = None
            state["action_text"] = None

    if state["issue_flag"]:
        print("\nWe are currently seeing an issue on your system.")
        print(f"Issue: {state['issue_text']}")
        print(f"Recommended action: {state['action_text']}")
        return state   # 🔴 IMPORTANT: STOP here (NO metrics)

    total_production = 0
    total_cloudiness = 0
    total_performance = 0
    days = 0

    with open("data/weekly_metrics.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["site_id"] == site_id:
                total_production += float(row["production_kwh"])
                total_cloudiness += float(row["cloudiness_percentage"])
                total_performance += float(row["performance_score"])
                days += 1

    if days > 0:
        avg_cloudiness = total_cloudiness / days
        avg_performance = total_performance / days
    else:
        avg_cloudiness = 0
        avg_performance = 0

    state["metrics"] = {
        "total_production_kwh": total_production,
        "avg_cloudiness": avg_cloudiness,
        "avg_performance": avg_performance,
        "days": days
    }

    print("\nYour system does not show any active faults.")

    if avg_cloudiness > 40:
        print(
            "However, the last week has been unusually cloudy at your location, "
            "which is likely why production was lower than normal."
        )
    elif avg_performance >= 90:
        print(
            f"Your system appears to be performing normally. "
            f"Last week’s total production was {total_production:.1f} kWh."
        )
    else:
        print(
            "We see a slight underperformance trend, but nothing critical yet. "
            "We’ll continue monitoring it."
        )

    return state
from state import State

def service_resolution_router_node(state: State) -> State:
    if state.get("next_flow") != "service_existing":
        return state

    print("\nDoes this answer your question?")
    print("1. I’m happy with this explanation")
    print("2. I still need help")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            state["service_resolved"] = True
            
            break
        elif choice == "2":
            state["service_resolved"] = False
            print("\nSorry to hear that. Let’s understand the issue in more detail.")
            break
        else:
            print("Invalid input. Please enter 1 or 2.")

    return state

def service_nps_and_close_node(state: State) -> State:
    
    if not state.get("service_resolved"):
        return state

    print("\nGreat, we’ll log that your query has been resolved.")

    
    ticket_id = f"RES-{int(time.time())}"

    state["ticket_id"] = ticket_id

    print(f"Your reference ID is: {ticket_id}")

    
    while True:
        try:
            score = int(
                input(
                    "\nOn a scale of 1 to 10, how satisfied are you with the support you received just now? "
                ).strip()
            )
            if 1 <= score <= 10:
                state["nps_score"] = score
                break
            else:
                print("Please enter a number between 1 and 10.")
        except ValueError:
            print("Please enter a valid number.")

    feedback = input(
        "\nAnything else you’d like to share about your experience? (Press Enter to skip): "
    ).strip()

    state["free_text_feedback"] = feedback if feedback else None

    print("\nThank you. Your feedback helps us improve. Have a great day!")

    return state
from state import State

def service_issue_capture_node(state: State) -> State:
    
    if state.get("service_resolved") is not False:
        return state

    print("\nSorry to hear that. Let’s understand the issue in a bit more detail.")

    print("What type of issue are you facing?")
    print("1. Production Issue")
    print("2. System Not Working")
    print("3. Communication Loss")
    print("4. Battery Issue")
    print("5. Other")

    issue_map = {
        "1": "Production Issue",
        "2": "System Not Working",
        "3": "Communication Loss",
        "4": "Battery Issue",
        "5": "Other",
    }

    while True:
        choice = input("Enter option number: ").strip()
        if choice in issue_map:
            state["issue_category"] = issue_map[choice]
            break
        else:
            print("Invalid choice. Please try again.")

    state["issue_description"] = input(
        "Please describe the issue in your own words: "
    ).strip()

    return state

def service_ticket_create_node(state: State) -> State:
    # Run only if escalation path
    if state.get("service_resolved") is not False:
        return state

    ticket_id = int(time.time())
    state["ticket_id"] = ticket_id

    with open("data/service_tickets.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            ticket_id,
            state["customer_id"],
            state["site_id"],
            state["issue_category"],
            state["issue_description"],
            "Open",
            time.strftime("%Y-%m-%d"),
        ])

    print("\nYour service ticket has been created successfully.")
    print(f"Ticket number: {ticket_id}")
    print("Our support team will reach out to you shortly.")

    return state
from state import State

def service_identity_not_found_node(state: State) -> State:
    if state.get("next_flow") != "service_new":
        return state

    print("\nWe couldn’t find a system in our records matching this email/phone.")
    print(
        "If you are an existing SunBun customer, please make sure you’re using "
        "the same email or phone number that you used for your monitoring portal."
    )

    print("\nWould you like to try a different email/phone?")
    print("1. Try again")
    print("2. No, continue anyway")

    while True:
        choice = input("Enter 1 or 2: ").strip()
        if choice == "1":
            state["retry_auth"] = True
            break
        elif choice == "2":
            state["retry_auth"] = False
            break
        else:
            print("Invalid input.")

    return state

def service_external_system_capture_node(state: State) -> State:
    if state.get("retry_auth") is not False:
        return state

    print(
        "\nIt looks like we don’t have your system in our records. "
        "We can still help, but we’ll need a few details about your setup."
    )

    state["system_details"] = {
        "system_size_kwp": input("Approximate system size (kWp): ").strip(),
        "inverter": input("Inverter brand/model: ").strip(),
        "installation_year": input("Year of installation: ").strip(),
        "monitoring_active": input("Is online monitoring active? (Yes/No): ").strip(),
    }

    state["installer_name"] = input(
        "Who installed your system? (Name or 'Don't remember'): "
    ).strip()

    print("\nPlease tell us about the issue.")

    print("1. Production Issue")
    print("2. System Not Working")
    print("3. Communication Loss")
    print("4. Battery Failure")
    print("5. Inverter Failure")
    print("6. Other")

    issue_map = {
        "1": "Production Issue",
        "2": "System Not Working",
        "3": "Communication Loss",
        "4": "Battery Failure",
        "5": "Inverter Failure",
        "6": "Other",
    }

    while True:
        choice = input("Enter option number: ").strip()
        if choice in issue_map:
            state["issue_category"] = issue_map[choice]
            break
        else:
            print("Invalid choice.")

    state["issue_description"] = input("Describe the issue: ").strip()

    return state


def service_external_ticket_create_node(state: State) -> State:
    if state.get("retry_auth") is not False:
        return state

    ticket_id = int(time.time())
    state["ticket_id"] = ticket_id

    with open("data/service_tickets.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            ticket_id,
            "",   
            "",  
            state["issue_category"],
            state["issue_description"],
            "Open",
            time.strftime("%Y-%m-%d"),
        ])

    print("\nWe’ve created a ticket for you.")
    print(f"Ticket ID: {ticket_id}")
    print("Our team will contact you to discuss next steps.")

    return state
    from state import State



def sales_existing_greeting_node(state: State) -> State:
    # Run only for existing sales customers
    if state.get("next_flow") != "sales_existing":
        return state

    print(
        f"\nHi {state['customer_name']}, "
        "how can we help with your solar plans today?"
    )

    # Check if proposals exist
    if state.get("has_proposals"):
        print("\nWe see that we’ve previously shared one or more proposals with you.")
        print("1. Review old proposals")
        print("2. Create new proposals")

        while True:
            choice = input("Enter 1 or 2: ").strip()
            if choice == "1":
                state["sales_choice"] = "review_old"
                break
            elif choice == "2":
                state["sales_choice"] = "create_new"
                break
            else:
                print("Invalid input. Please enter 1 or 2.")
    else:
        # No proposals → directly go to new proposal flow later
        state["sales_choice"] = "create_new"

    return state
def sales_review_old_proposals_node(state: State) -> State:
    if state.get("sales_choice") != "review_old":
        return state

    print("\nHere are the proposals we’ve previously shared with you:")

    found = False

    with open("data/proposals.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["customer_id"] == state["customer_id"]:
                found = True
                print(
                    f"- {row['proposal_name']} "
                    f"(₹{row['approx_price']}, Status: {row['status']})"
                )

    if not found:
        print("No previous proposals found.")
        state["sales_choice"] = "create_new"

    return state

def sales_existing_proposal_select_node(state: State) -> State:
    # Run only after reviewing old proposals
    if state.get("sales_choice") != "review_old":
        return state

    print("\nWould you like to proceed with one of these proposals, or generate new options?")
    print("1. Proceed with selected proposal")
    print("2. Generate new options")

    while True:
        choice = input("Enter 1 or 2: ").strip()

        if choice == "1":
            # Proposal already selected in 6.2 UI
            state["next_sales_step"] = "confirmation"   # 6.4
            break

        elif choice == "2":
            state["next_sales_step"] = "new_proposals"  # 6.3
            break

        else:
            print("Invalid input. Please enter 1 or 2.")

    return state
def sales_proposal_confirmation_node(state: State) -> State:
    print("\n--- Proposal Confirmation ---")
    print("Thank you for choosing to proceed with the existing proposal.")

    inside_sales_available = False

    with open("data/agent_availability.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["department"].lower() == "sales" and row["is_online"] == "True":
                inside_sales_available = True
                break

    if inside_sales_available:
        print("\nA sales representative is available right now.")
        print("How would you like to continue?")
        print("1. Call")
        print("2. Chat")

        while True:
            choice = input("Enter 1 or 2: ").strip()
            if choice == "1":
                print("\nWe’ve scheduled a call with our sales team.")
                break
            elif choice == "2":
                print("\nConnecting you to a live chat...")
                break
            else:
                print("Invalid input.")
    else:
        print("\nOur sales team is currently unavailable.")
        print("We’ve logged your interest and will reach out shortly.")

    print("\nThank you for considering SunBun.")
    return state

def sales_info_capture_node(state: State) -> State:
    print("\n--- New Proposal: Basic Information ---")

    # Name (prefill if known)
    if state.get("customer_name"):
        name = input(
            f"Name [{state['customer_name']}]: "
        ).strip()
        state["sales_profile"] = {"name": name or state["customer_name"]}
    else:
        state["sales_profile"] = {
            "name": input("Your name: ").strip()
        }

    state["sales_profile"]["postal_code"] = input(
        "Postal code: "
    ).strip()
    state["sales_profile"]["city"] = input(
        "City: "
    ).strip()

    # Complement contact
    if state["contact"]["email"] is None:
        state["contact"]["email"] = input(
            "Email address: "
        ).strip()
    if state["contact"]["phone"] is None:
        state["contact"]["phone"] = input(
            "Phone number: "
        ).strip()

    return state
def sales_segment_node(state: State) -> State:
    print("\nCustomer type:")
    print("1. Residential")
    print("2. Commercial")
    print("3. Industrial")

    segment_map = {
        "1": "Residential",
        "2": "Commercial",
        "3": "Industrial",
    }

    while True:
        choice = input("Enter 1, 2, or 3: ").strip()
        if choice in segment_map:
            state["sales_profile"]["segment"] = segment_map[choice]
            break
        else:
            print("Invalid choice.")

    return state
def sales_demand_node(state: State) -> State:
    print("\nElectricity usage details:")

    state["sales_profile"]["monthly_bill"] = float(
        input("Average monthly electricity bill: ").strip()
    )

    state["sales_profile"]["expected_growth_pct"] = float(
        input("Expected % increase in usage in next few years: ").strip()
    )

    return state
def sales_preference_node(state: State) -> State:
    print("\nDesign preferences:")

    while True:
        options = input("How many options would you like to evaluate (1–3)? ").strip()
        if options in {"1", "2", "3"}:
            state["sales_profile"]["num_options"] = int(options)
            break
        else:
            print("Enter 1, 2, or 3.")

    print("\nDo you have brand preferences?")
    print("1. Yes")
    print("2. No (choose tier)")

    if input("Enter 1 or 2: ").strip() == "1":
        state["sales_profile"]["brand_preference"] = {
            "inverter": input("Preferred inverter brand (or leave blank): ").strip(),
            "module": input("Preferred module brand (or leave blank): ").strip(),
        }
        state["sales_profile"]["tier"] = None
    else:
        print("\nPreferred tier:")
        print("1. Premium")
        print("2. Standard")
        print("3. Budget")

        tier_map = {"1": "Premium", "2": "Standard", "3": "Budget"}
        while True:
            t = input("Enter 1, 2, or 3: ").strip()
            if t in tier_map:
                state["sales_profile"]["tier"] = tier_map[t]
                state["sales_profile"]["brand_preference"] = None
                break
            else:
                print("Invalid choice.")

    return state


def sales_backend_generate_node(state: State) -> State:
    print("\nBackend proposal generation in progress...")

    profile = state["sales_profile"]

    bill = profile["monthly_bill"]
    growth = profile["expected_growth_pct"]
    options = profile["num_options"]

    # Simple deterministic sizing formula
    base_kw = round(bill / 1500, 1)
    adjusted_kw = round(base_kw * (1 + growth / 100), 1)

    proposals = []

    for i in range(options):
        size = round(adjusted_kw + (i * 0.5), 1)

        if profile.get("tier"):
            tier = profile["tier"]
            inverter = f"{tier} Tier Inverter"
            module = f"{tier} Tier Module"
        else:
            inverter = profile["brand_preference"]["inverter"] or "Standard Inverter"
            module = profile["brand_preference"]["module"] or "Standard Module"

        estimated_savings = round(size * 12000)
        price_low = int(size * 55000)
        price_high = int(size * 65000)

        proposals.append({
            "size": size,
            "inverter": inverter,
            "module": module,
            "savings": estimated_savings,
            "price_range": f"₹{price_low} – ₹{price_high}",
            "link": f"https://solyield.com/proposal/{i+1}"
        })

    state["proposals"] = proposals
    return state
def sales_show_generated_node(state: State) -> State:
    proposals = state.get("proposals", [])

    print("\nHere are your customized solar proposals:\n")

    for idx, p in enumerate(proposals, start=1):
        print(f"Option {idx}")
        print(f"System Size: {p['size']} kW")
        print(f"Inverter: {p['inverter']}")
        print(f"Module: {p['module']}")
        print(f"Estimated Annual Savings: ₹{p['savings']}")
        print(f"Estimated Price Band: {p['price_range']}")
        print(f"View Full Proposal: {p['link']}")
        print("-" * 40)

    print("Our sales team will contact you to discuss the best option.")
    return state
