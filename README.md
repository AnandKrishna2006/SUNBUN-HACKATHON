### SunBun Customer Support Agent

This project implements an AI-powered customer support assistant for SunBun using a structured agent architecture. The deterministic backend logic developed in Week-1 was extended in Week-2 into an agent-based workflow using LangGraph. The assistant is exposed through HTTP APIs and follows the Aegra Agent Protocol, enabling conversational interactions through thread-based communication. The system is containerized using Docker and structured to support modular service and sales workflows through a state-driven graph architecture.

### Week-2 Implementations

* Integrated **LangGraph workflow orchestration** for SunBun service and sales flows
* Implemented **conversation state management** to maintain context across workflow nodes
* Built an **agent workflow graph** connecting authentication, support routing, and ticket handling logic
* Integrated the backend with the **Aegra Agent Protocol API**
* Enabled **HTTP-based assistant interaction through API endpoints**
* Implemented **thread-based conversation handling** using `/threads` and `/runs` endpoints
* Configured **assistant registration and execution through the API server**
* Containerized the backend using **Docker for consistent deployment**
* Integrated **PostgreSQL for managing conversation threads and run state**


## System Screenshots

### API Endpoints Overview
![API](screenshots/api_endpoints_overview.png)

### Threads and Runs API
![Threads](screenshots/threads_and_runs_api.png)

### System Health Check
![Health](screenshots/system_health_check.png)

### Docker Containers Running
![Docker](screenshots/docker_containers_running.png)

### Server Initialization Logs
![Logs](screenshots/server_initialization_logs.png)



## Demo Video

Watch the project demonstration here:

[DEMO VIDEO](https://drive.google.com/file/d/1_KfJLZzAzjAP-g466rPg3JsClZZzchCl/view?usp=drive_link)