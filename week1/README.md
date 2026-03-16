The SunBun Assistant is implemented as a deterministic state-graph backend, following the Week 1 specification 
APPROACH:
I modeled the assistant as a structured state machine where:
A centralized typed State object holds the entire session context.
Each business step (authentication, customer lookup, routing, service diagnostics, proposal generation, ticket creation) is implemented as a separate deterministic node function.
Nodes update the shared state and the graph controls transitions based on explicit conditions.
All flows (Sales and Service) strictly follow the provided specification. The system is fully rule-based, ensuring that identical inputs always produce identical outputs. No LLM randomness is used.

ARCHITECTURE:
The architecture consists of:

State Layer
A strongly-typed State (TypedDict) that tracks session_id, authentication status, customer metadata, issue details, sales profile, proposals, and ticket information.

Graph Orchestration Layer
A deterministic graph (built using LangGraph/Aegra-style orchestration) where:
Each node represents a business action.
Guard conditions control flow transitions.
State is mutated only through node execution.

Data Layer (CSV-backed Simulation)
All backend data (customers, OTP, site issues, metrics, proposals, tickets, agent availability) is read from and written to CSV files to simulate enterprise database interactions.

This layered design ensures:
Clear separation of concerns
Deterministic execution
Maintainable orchestration
Easy extensibility to API and UI integration
## Screenshots

![Photo 1](screenshots/photo1.jpg)
![Photo 2](screenshots/photo2.jpg)
![Photo 3](screenshots/photo3.jpg)
![Photo 4](screenshots/photo4.jpg)

## Video Walkthrough

[Demo video](https://drive.google.com/file/d/174X4sxqBiSHJBi3N1fEC2h5VRhiUadln/view?usp=drive_link)