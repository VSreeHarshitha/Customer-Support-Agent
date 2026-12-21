# Agentic AI Customer Support Assistant

An AI-powered customer support application that automates customer queries using LLMs, RAG, and agentic workflows. It helps customers with product information, order details, shipping, returns, refunds, and support requests.

The application combines a Streamlit frontend, FastAPI backend, Supabase database, LangGraph agent workflow, and MCP tools to provide an intelligent customer support experience.

## Features

### Customer Features
- Customer registration and login.
- Browse available products.
- Add products to cart.
- Place orders with simulated payment.
- View order details.
- Submit return and exchange requests.
- Create and manage support tickets.
- Interact with the AI Customer Support Assistant.

### Admin Features
- Admin dashboard with business statistics.
- Product management.
- Order management.
- Customer management.
- Return and exchange request management.
- Support ticket management.
- Knowledge Base document management.
- AI Agent execution monitoring.

### AI Customer Support Assistant
- Answers customer queries using an LLM.
- Retrieves relevant information from the knowledge base.
- Uses BM25 for keyword-based document retrieval.
- Uses LangGraph for agent orchestration.
- Uses MCP tools to interact with application functionality.
- Uses Guardrails AI for input and output validation.
- Uses LangSmith for tracing and debugging.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | Supabase PostgreSQL |
| LLM | Groq API |
| LLM Integration | LangChain |
| Agent Orchestration | LangGraph |
| Tool Integration | Model Context Protocol (MCP) |
| Retrieval | BM25 |
| Document Processing | PyPDF |
| Text Splitting | LangChain Text Splitters |
| Input/Output Validation | Guardrails AI |
| LLM Monitoring | LangSmith |
| API Monitoring | Prometheus |
| Dashboard Visualization | Grafana |
| Containerization | Docker |
| Container Orchestration | Docker Compose |

## RAG Architecture

The application uses a BM25-based retrieval approach instead of vector embeddings.

### Document Processing

1. Admin uploads knowledge base PDF documents.
2. Documents are retrieved from Supabase.
3. PDF content is extracted.
4. Documents are split into smaller chunks.
5. BM25 indexes the document chunks during retrieval.

### Retrieval Workflow

```text
       User Query
            |
            v
      Text Processing
            |
            v
       BM25 Search
            |
            v
   Relevance Score Calculation
            |
            v
    Top 3 Relevant Chunks
            |
            v
       Relevant Context
            |
            v
         Groq LLM
            |
            v
     Generated Response
```

BM25 uses keyword-based relevance scoring to retrieve relevant document chunks without requiring an embedding model or vector database.

## Agent Architecture

The AI assistant uses LangGraph to manage the agent workflow.

```text
       Customer Query
              |
              v
        Guardrails Input
          Validation
              |
              v
         LangGraph Agent
              |
              v
          Groq LLM
              |
              v
        MCP Tool Calling
              |
       +------+------+
       |      |      |
       v      v      v
    Product  Order  Knowledge
     Tool    Tool   Base Search
                       |
                       v
                    BM25
       |
       v
   Tool Results
       |
       v
   LLM Response
       |
       v
 Guardrails Output
    Validation
       |
       v
 Customer Response
```

### MCP Tools

The application provides the following tools:

1. `product_details` – Retrieves product information.
2. `order_details` – Retrieves specific order information.
3. `customer_orders` – Retrieves customer orders.
4. `knowledge_base_search` – Searches policy documents using BM25.
5. `submit_return_request` – Submits return requests.
6. `submit_support_ticket` – Creates support tickets.

## Project Structure

```text
Customer_SSupport_AI_Agent/
│
├── ai_agent/
│   ├── guardrails/
│   │   └── validation.py
│   │
│   ├── mcp/
│   │   └── mcp_server.py
│   │
│   ├── rag/
│   │   ├── document_loader.py
│   │   ├── text_splitter.py
│   │   ├── retriever.py
│   │   └── vector_store.py
│   │
│   ├── langgraph_workflow.py
│   └── tools.py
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
│   ├── app.py
│   └── config.py
│
├── data/
│   └── knowledge_base/
│
├── prometheus/
│   └── prometheus.yml
│
├── .env
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/VSreeHarshitha/Customer-Support-Agent.git
```

```bash
cd Customer_SSupport_AI_Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Configure the following variables:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_PUBLISHABLE_KEY=your_supabase_key

GROQ_API_KEY=your_groq_api_key

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=CSA
```

Never commit your actual API keys or credentials to GitHub.

### 5. Run the FastAPI Backend

```bash
uvicorn backend.main:fastapi_obj --reload
```

Backend runs at:

```text
http://127.0.0.1:8000
```

### 6. Run the Streamlit Frontend

Open another terminal and activate the virtual environment.

```bash
streamlit run frontend/app.py
```

Frontend runs at:

```text
http://localhost:8501
```

## Docker Deployment

The project supports Docker-based containerization using Docker Compose.

Build and start all services:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

Stop all services:

```bash
docker compose down
```

### Monitoring

| Service | URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Monitoring and Observability

### Prometheus
Collects backend API performance metrics, including:
- Total HTTP requests.
- Request rate.
- Average response time.
- HTTP status codes.
- Requests in progress.

### Grafana
Visualizes application performance metrics through dashboards.

### LangSmith
Provides:
- LLM execution tracing.
- Agent workflow monitoring.
- Tool execution tracking.
- Debugging and evaluation support.

## Important Notes

- BM25 is a keyword-based retrieval algorithm, not semantic vector search.
- The application does not require Sentence Transformers or ChromaDB for knowledge base retrieval.
- BM25 indexes document chunks in memory during retrieval.
- Customer-specific and private order/return operations require proper customer identity integration before production use.
- Payment processing is simulated for demonstration purposes.

## Future Improvements

- Customer identity integration.
- Improved retrieval relevance.
- Production payment gateway integration.
- Real-time order tracking.
- Cloud deployment.
- Advanced AI agent monitoring.

## Author

**Sree Harshitha**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: [VSreeHarshitha](https://github.com/VSreeHarshitha)