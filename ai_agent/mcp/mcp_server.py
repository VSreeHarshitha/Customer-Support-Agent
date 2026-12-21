from mcp.server.fastmcp import FastMCP

from ai_agent.rag.retriever import search_documents

from ai_agent.tools import (
    get_product_details,
    get_order_details,
    get_customer_orders,
    create_return_request,
    create_support_ticket
)


mcp = FastMCP("Customer Support MCP Server")


@mcp.tool()
def product_details(product_name: str):
    """Get product details from the Supabase products table."""

    result = get_product_details.invoke({
        "product_name": product_name
    })

    return result


@mcp.tool()
def order_details(customer_id: str, order_number: str):
    """Get a specific customer's order details."""

    result = get_order_details.invoke({
        "customer_id": customer_id,
        "order_number": order_number
    })

    return result


@mcp.tool()
def customer_orders(customer_id: str):
    """Get all orders belonging to a customer."""

    result = get_customer_orders.invoke({
        "customer_id": customer_id
    })

    return result


@mcp.tool()
def knowledge_base_search(query: str):
    """Search the knowledge base using BM25 retrieval."""

    results = search_documents(query)

    return [
        {
            "source": result["source"],
            "page": result["page"],
            "content": result["text"]
        }
        for result in results
    ]


@mcp.tool()
def submit_return_request(
    user_id: str,
    order_id: str,
    order_item_id: str,
    reason: str,
    description: str
):
    """Submit a return request for an eligible delivered order."""

    result = create_return_request.invoke({
        "user_id": user_id,
        "order_id": order_id,
        "order_item_id": order_item_id,
        "reason": reason,
        "description": description
    })

    return result


@mcp.tool()
def submit_support_ticket(
    user_id: str,
    order_id: str,
    subject: str,
    category: str,
    description: str,
    priority: str
):
    """Create a customer support ticket."""

    result = create_support_ticket.invoke({
        "user_id": user_id,
        "order_id": order_id,
        "subject": subject,
        "category": category,
        "description": description,
        "priority": priority
    })

    return result


if __name__ == "__main__":

    mcp.run(transport="stdio")