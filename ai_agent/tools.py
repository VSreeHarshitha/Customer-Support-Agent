from langchain_core.tools import tool
from backend.main import sup_obj
from ai_agent.rag.retriever import search_documents
import uuid

@tool
def get_order_details(customer_id: str, order_number: str):
    """Get order details using customer ID and order number."""

    res_from_table = sup_obj.table("orders").select("*").eq(
        "customer_id", customer_id
    ).eq(
        "order_number", order_number
    ).execute()

    if res_from_table.data:
        return res_from_table.data

    return "Order not found."


@tool
def get_customer_orders(customer_id: str):
    """Get all orders placed by a customer."""

    res_from_table = sup_obj.table("orders").select("*").eq(
        "customer_id", customer_id
    ).order("created_at", desc=True).execute()

    if res_from_table.data:
        return res_from_table.data

    return "No orders found."


@tool
def get_product_details(product_name: str):
    """Search for product details using its name."""

    res_from_table = sup_obj.table("products").select("*").ilike(
        "name", f"%{product_name}%"
    ).execute()

    if res_from_table.data:
        return res_from_table.data

    return "Product not found."


@tool
def search_knowledge_base(query: str):
    """Search customer support policies, FAQs, shipping and refund information."""

    results = search_documents(query)

    documents = []

    for result in results:

        documents.append({
            "content": result.page_content,
            "source": result.metadata["source"],
            "page": result.metadata["page"]
        })

    return documents

@tool
def get_order_details(customer_id: str, order_number: str):
    """Get details of a specific order belonging to a customer."""

    res_from_table = sup_obj.table("orders").select("*").eq(
        "customer_id", customer_id
    ).eq(
        "order_number", order_number
    ).execute()

    if res_from_table.data:
        return res_from_table.data

    return "Order not found."


@tool
def get_customer_orders(customer_id: str):
    """Get all orders placed by a specific customer."""

    res_from_table = sup_obj.table("orders").select("*").eq(
        "customer_id", customer_id
    ).order("created_at", desc=True).execute()

    if res_from_table.data:
        return res_from_table.data

    return "No orders found."

@tool
def create_return_request(
    user_id: str,
    order_id: str,
    order_item_id: str,
    reason: str,
    description: str
):
    """Create a return request for an eligible delivered order."""

    # Check order ownership
    order_res = sup_obj.table("orders").select("*").eq(
        "id", order_id
    ).eq(
        "customer_id", user_id
    ).execute()

    if not order_res.data:
        return "Order not found."

    order = order_res.data[0]

    # Check order status
    if order["order_status"] != "delivered":
        return "Only delivered orders are eligible for returns."

    # Check order item
    item_res = sup_obj.table("order_items").select("*").eq(
        "id", order_item_id
    ).eq(
        "order_id", order_id
    ).execute()

    if not item_res.data:
        return "Order item not found."

    # Generate return number
    return_number = "RET-" + str(uuid.uuid4())[:8].upper()

    # Insert return request
    res_from_table = sup_obj.table("return_requests").insert({
        "return_number": return_number,
        "order_id": order_id,
        "customer_id": user_id,
        "order_item_id": order_item_id,
        "reason": reason,
        "description": description,
        "return_status": "pending"
    }).execute()

    if res_from_table.data:
        return {
            "message": "Return request created successfully",
            "return_number": return_number
        }

    return "Unable to create return request."

@tool
def create_support_ticket(
    user_id: str,
    order_id: str,
    subject: str,
    category: str,
    description: str,
    priority: str
):
    """Create a customer support ticket for an issue."""

    ticket_number = "TKT-" + str(uuid.uuid4())[:8].upper()

    res_from_table = sup_obj.table("support_tickets").insert({
        "ticket_number": ticket_number,
        "customer_id": user_id,
        "order_id": order_id,
        "subject": subject,
        "category": category,
        "description": description,
        "priority": priority,
        "ticket_status": "open"
    }).execute()

    if res_from_table.data:
        return {
            "message": "Support ticket created successfully",
            "ticket_number": ticket_number
        }

    return "Unable to create support ticket."