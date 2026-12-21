import asyncio
import os
import sys

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient

from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

from langsmith import traceable

from ai_agent.guardrails.validation import validate_input, validate_output


# Load Environment Variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=GROQ_API_KEY
)


# Connect to MCP Server
client = MultiServerMCPClient(
    {
        "customer_support": {
            "command": sys.executable,
            "args": ["-m", "ai_agent.mcp.mcp_server"],
            "transport": "stdio"
        }
    }
)


# Create LangGraph Workflow
async def create_workflow():

    # Get MCP Tools
    tools = await client.get_tools()

    print("Available Tools:")

    for tool in tools:
        print(tool.name)

    # Bind Tools to LLM
    llm_with_tools = llm.bind_tools(tools)

    # Agent Node
    async def agent_node(state: MessagesState):

        response = await llm_with_tools.ainvoke(
            state["messages"]
        )

        return {
            "messages": [response]
        }

    # Tool Node
    tool_node = ToolNode(tools)

    # Build Graph
    workflow = StateGraph(MessagesState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)

    # Define Connections
    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        tools_condition
    )

    workflow.add_edge("tools", "agent")

    # Compile Graph
    graph = workflow.compile()

    return graph


# Get AI Agent Response with LangSmith Tracing
@traceable(
    name="CSA Customer Support Agent",
    run_type="chain"
)
async def get_agent_response(query):

    # Input Validation
    validated_query = validate_input(query)

    # Create Workflow
    graph = await create_workflow()

    # Execute LangGraph
    response = await graph.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": validated_query
                }
            ]
        },
        config={
            "run_name": "CSA LangGraph Workflow",
            "tags": ["customer-support", "langgraph", "mcp"],
            "metadata": {
                "application": "Customer Support AI Agent",
                "framework": "LangGraph"
            }
        }
    )

    # Get Final Response
    final_response = response["messages"][-1].content

    # Output Validation
    validated_response = validate_output(final_response)

    return validated_response


# Test Workflow
async def main():

    query = input("\nCustomer: ")

    response = await get_agent_response(query)

    print("\nAI Agent:", response)


if __name__ == "__main__":
    asyncio.run(main())