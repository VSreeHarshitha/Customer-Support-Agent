# Customer Support AI Agent

An Agentic AI-powered customer support application that automates customer queries, retrieves information from a knowledge base, and assists customers with common e-commerce support operations.

## Project Overview

Customer support is an essential part of every e-commerce business. Customers frequently need assistance with product information, order status, shipping policies, returns, refunds, and other queries.

Traditional customer support systems often depend on human representatives to handle repetitive queries, resulting in longer response times and increased workload.

To address these challenges, I developed **Customer Support AI Agent**, an AI-powered application that uses Agentic AI, Retrieval-Augmented Generation (RAG), and tool calling to provide intelligent and context-aware customer support.

The application uses LangGraph to coordinate agent execution, MCP tools to interact with application services, and a RAG pipeline to retrieve relevant information from the knowledge base.

## Why I Built This Project

I wanted to explore how Agentic AI can solve practical problems beyond basic question-answering chatbots.

The main objectives were:

- Automate repetitive customer support queries.
- Provide quick and context-aware responses.
- Retrieve accurate answers from company policy documents.
- Allow AI agents to interact with application tools.
- Reduce the manual workload of customer support teams.
- Monitor AI agent execution and application performance.

This project helped me understand how LLMs, RAG, agent workflows, APIs, databases, and monitoring systems work together in a real-world application.

## Key Features

### Customer Module
- Customer registration and login.
- Browse available products.
- Add products to cart.
- Simulated checkout and payment.
- View order history.
- Cancel orders.
- Submit return and exchange requests.
- Create and track support tickets.
- Interact with the AI customer support chatbot.

### Admin Module
- Admin dashboard.
- Product management.
- Order management.
- Customer management.
- Return and exchange request management.
- Support ticket management.
- AI agent execution monitoring.
- Knowledge base document management.

### AI Agent Capabilities
- Answers customer queries using an LLM.
- Retrieves information from the knowledge base using RAG.
- Uses MCP tools to access application functionality.
- Orchestrates tool execution through LangGraph.
- Validates inputs and outputs using Guardrails AI.
- Tracks agent executions using LangSmith.

### Monitoring
- API metrics collection using Prometheus.
- Application performance visualization using Grafana.
- Agent execution logging in Supabase.

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | Supabase PostgreSQL |
| Programming Language | Python |
| LLM | Groq API |
| Agent Framework | LangChain, LangGraph |
| Tool Integration | Model Context Protocol (MCP) |
| RAG | Retrieval-Augmented Generation |
| Vector Database | ChromaDB |
| Embeddings | Hugging Face Sentence Transformers |
| Input/Output Validation | Guardrails AI |
| Agent Tracing | LangSmith |
| Monitoring | Prometheus, Grafana |
| Containerization | Docker, Docker Compose |

## Application Architecture

```text
                 CUSTOMER / ADMIN
                        |
                        v
                STREAMLIT FRONTEND
                        |
                        v
                  FASTAPI BACKEND
                        |
                        v
               LANGGRAPH AI AGENT
                        |
              +---------+---------+
              |                   |
              v                   v
          GROQ LLM             MCP TOOLS
                                  |
                    +-------------+-------------+
                    |             |             |
                    v             v             v
                Products       Orders       Knowledge Base
                    |             |             |
                    +-------------+-------------+
                                  |
                                  v
                              CHROMADB
                                  |
                                  v
                         RETRIEVED CONTEXT

       GUARDRAILS AI  - Input/Output Validation
       LANGSMITH     - Agent Tracing
       PROMETHEUS    - Metrics Collection
       GRAFANA       - Monitoring Dashboard
       SUPABASE      - Application Database
```

## Project Structure

```text
Customer_SSupport_AI_Agent/
│
├── ai_agent/
│   ├── guardrails/
│   ├── mcp/
│   ├── rag/
│   └── langgraph_workflow.py
│
├── backend/
│   ├── utils/
│   ├── config.py
│   ├── database.py
│   └── main.py
│
├── frontend/
│   ├── components/
│   ├── pages/
│   │   ├── customer_dashboard.py
│   │   └── admin_dashboard.py
│   ├── app.py
│   └── config.py
│
├── data/
│   └── knowledge_base/
│
├── prometheus/
│   └── prometheus.yml
│
├── chroma_db/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/VSreeHarshitha/Customer-Support-Agent.git
```

Navigate to the project directory:

```bash
cd Customer_SSupport_AI_Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Add the required configuration:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_PUBLISHABLE_KEY=your_supabase_key

GROQ_API_KEY=your_groq_api_key

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=your_langsmith_endpoint
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=CSA
```

Replace the placeholder values with your actual credentials.

**Important:** Never upload your `.env` file or API keys to GitHub.

## Running the Application Locally

The frontend and backend run separately in two terminals.

### Terminal 1: Start the Backend

Make sure your virtual environment is activated.

From the project root, execute:

```bash
uvicorn backend.main:fastapi_obj --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

FastAPI Swagger Documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2: Start the Frontend

Open another terminal and activate the virtual environment.

Run:

```bash
streamlit run frontend/app.py
```

Frontend URL:

```text
http://localhost:8501
```

The Streamlit frontend communicates with the FastAPI backend through HTTP API requests.

## Running with Docker

Make sure Docker Desktop is running.

From the project root, execute:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f
```

Stop the application:

```bash
docker compose down
```

### Docker Application URLs

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| Swagger Documentation | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Future Enhancements

- Customer identity integration for personalized agent interactions.
- Advanced conversational memory.
- Improved agent evaluation and performance analysis.
- Enhanced security and authentication.
- Cloud deployment and scalability improvements.

## Author

**Vakkantham Sree Harshitha**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: [VSreeHarshitha](https://github.com/VSreeHarshitha)

---

*Built as a practical exploration of Agentic AI, RAG, and intelligent customer support automation.*
