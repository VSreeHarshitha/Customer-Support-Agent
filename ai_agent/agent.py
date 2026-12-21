import asyncio
import os
import sys

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from ai_agent.prompts import CUSTOMER_SUPPORT_PROMPT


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


# Create LangChain Agent
async def get_agent_response(query):

    # Get tools from MCP Server
    tools = await client.get_tools()

    print("\nAvailable Agent Tools:")

    for tool in tools:
        print(tool.name)

    # Create Agent
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=CUSTOMER_SUPPORT_PROMPT
    )

    # Execute Agent
    response = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        }
    )

    # Get final response
    final_response = response["messages"][-1].content

    return final_response


# Test Agent
async def main():

    query = input("\nCustomer: ")

    answer = await get_agent_response(query)

    print("\nAI Agent:", answer)


if __name__ == "__main__":
    asyncio.run(main())