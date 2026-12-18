import streamlit as st
import uuid
from fastapi import FastAPI, UploadFile, File, Form
from prometheus_fastapi_instrumentator import Instrumentator
from supabase import create_client
from dotenv import load_dotenv
import os
import time

load_dotenv()

fastapi_obj = FastAPI()
Instrumentator().instrument(fastapi_obj).expose(fastapi_obj)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")

sup_obj = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)


@fastapi_obj.post("/chat")
async def chat(data: dict):

    from ai_agent.langgraph_workflow import get_agent_response

    query = data["query"]

    start_time = time.time()

    response = await get_agent_response(query)

    execution_time = time.time() - start_time

    sup_obj.table("agent_execution_logs").insert({
        "tool_name": "customer_support_agent",
        "user_query": query,
        "execution_status": "success",
        "execution_result": response,
        "execution_time": execution_time
    }).execute()

    return {"response": response}

#admin dashboard
@fastapi_obj.get("/admin_dashboard_stats")
def admin_dashboard_stats():

    customers = sup_obj.table("profiles").select(
        "id", count="exact"
    ).eq("role", "customer").execute()

    products = sup_obj.table("products").select(
        "id", count="exact"
    ).execute()

    orders = sup_obj.table("orders").select(
        "id", count="exact"
    ).execute()

    pending_orders = sup_obj.table("orders").select(
        "id", count="exact"
    ).eq("order_status", "pending").execute()

    open_tickets = sup_obj.table("support_tickets").select(
        "id", count="exact"
    ).in_("ticket_status", ["open", "in_progress"]).execute()

    pending_returns = sup_obj.table("return_requests").select(
        "id", count="exact"
    ).eq("return_status", "pending").execute()

    pending_exchanges = sup_obj.table("exchange_requests").select(
        "id", count="exact"
    ).eq("exchange_status", "pending").execute()

    payments = sup_obj.table("payments").select(
        "amount"
    ).eq("payment_status", "success").execute()

    total_revenue = sum(
        float(payment["amount"]) for payment in payments.data
    )

    return {
        "total_customers": customers.count or 0,
        "total_products": products.count or 0,
        "total_orders": orders.count or 0,
        "pending_orders": pending_orders.count or 0,
        "open_tickets": open_tickets.count or 0,
        "pending_returns": pending_returns.count or 0,
        "pending_exchanges": pending_exchanges.count or 0,
        "total_revenue": total_revenue
    }
#get recent orders
@fastapi_obj.get("/admin_recent_orders")
def admin_recent_orders():

    res_from_table = sup_obj.table("orders").select(
        "*, profiles(full_name, email)"
    ).order("created_at", desc=True).limit(5).execute()

    return {
        "orders": res_from_table.data
    }
#get reccent customers
@fastapi_obj.get("/admin_recent_customers")
def admin_recent_customers():

    res_from_table = sup_obj.table("profiles").select("*").eq(
        "role", "customer"
    ).order("created_at", desc=True).limit(5).execute()

    return {
        "customers": res_from_table.data
    }
#get recent suppport tktts admin
@fastapi_obj.get("/admin_recent_tickets")
def admin_recent_tickets():

    res_from_table = sup_obj.table("support_tickets").select(
        "*, profiles(full_name, email)"
    ).order("created_at", desc=True).limit(5).execute()

    return {
        "tickets": res_from_table.data
    }
#add products admin
@fastapi_obj.post("/admin_add_product")
def admin_add_product(incoming_data: dict):

    res_from_table = sup_obj.table("products").insert({
        "name": incoming_data["name"],
        "description": incoming_data["description"],
        "price": incoming_data["price"],
        "category": incoming_data["category"],
        "image_url": incoming_data["image_url"],
        "stock_quantity": incoming_data["stock_quantity"],
        "is_available": True
    }).execute()

    if res_from_table.data:
        return {"message": "Product added successfully"}

    return {"message": "Unable to add product"}
#update product admin
@fastapi_obj.post("/admin_update_product")
def admin_update_product(incoming_data: dict):

    res_from_table = sup_obj.table("products").update({
        "name": incoming_data["name"],
        "description": incoming_data["description"],
        "price": incoming_data["price"],
        "category": incoming_data["category"],
        "image_url": incoming_data["image_url"],
        "stock_quantity": incoming_data["stock_quantity"],
        "is_available": incoming_data["is_available"]
    }).eq("id", incoming_data["product_id"]).execute()

    if res_from_table.data:
        return {"message": "Product updated successfully"}

    return {"message": "Unable to update product"}
#deleted product admin
@fastapi_obj.post("/admin_delete_product")
def admin_delete_product(incoming_data: dict):

    res_from_table = sup_obj.table("products").delete().eq(
        "id", incoming_data["product_id"]
    ).execute()

    if res_from_table.data:
        return {"message": "Product deleted successfully"}

    return {"message": "Unable to delete product"}
#get all orders admin
@fastapi_obj.get("/admin_get_orders")
def admin_get_orders():

    res_from_table = sup_obj.table("orders").select(
        "*, profiles(full_name, email, phone)"
    ).order("created_at", desc=True).execute()

    return {
        "message": "Orders fetched successfully",
        "orders": res_from_table.data
    }
#get order details
@fastapi_obj.get("/admin_get_order_items/{order_id}")
def admin_get_order_items(order_id: str):

    res_from_table = sup_obj.table("order_items").select("*").eq(
        "order_id", order_id
    ).execute()

    return {
        "message": "Order items fetched successfully",
        "items": res_from_table.data
    }
#update order status admin
@fastapi_obj.post("/admin_update_order_status")
def admin_update_order_status(incoming_data: dict):

    res_from_table = sup_obj.table("orders").update({
        "order_status": incoming_data["order_status"]
    }).eq("id", incoming_data["order_id"]).execute()

    if res_from_table.data:
        return {"message": "Order status updated successfully"}

    return {"message": "Unable to update order status"}
#get all return req 
@fastapi_obj.get("/admin_get_returns")
def admin_get_returns():

    res_from_table = sup_obj.table("return_requests").select(
        "*, profiles(full_name, email), orders(order_number)"
    ).order("created_at", desc=True).execute()

    return {
        "message": "Return requests fetched successfully",
        "returns": res_from_table.data
    }
#get all exchange requests
@fastapi_obj.get("/admin_get_exchanges")
def admin_get_exchanges():

    res_from_table = sup_obj.table("exchange_requests").select(
        "*, profiles(full_name, email), orders(order_number)"
    ).order("created_at", desc=True).execute()

    return {
        "message": "Exchange requests fetched successfully",
        "exchanges": res_from_table.data
    }
#update return status
@fastapi_obj.post("/admin_update_return")
def admin_update_return(incoming_data: dict):

    res_from_table = sup_obj.table("return_requests").update({
        "return_status": incoming_data["return_status"]
    }).eq("id", incoming_data["return_id"]).execute()

    if res_from_table.data:
        return {"message": "Return status updated successfully"}

    return {"message": "Unable to update return status"}
#update exchange status
@fastapi_obj.post("/admin_update_exchange")
def admin_update_exchange(incoming_data: dict):

    res_from_table = sup_obj.table("exchange_requests").update({
        "exchange_status": incoming_data["exchange_status"]
    }).eq("id", incoming_data["exchange_id"]).execute()

    if res_from_table.data:
        return {"message": "Exchange status updated successfully"}

    return {"message": "Unable to update exchange status"}
#get all supports
@fastapi_obj.get("/admin_get_tickets")
def admin_get_tickets():

    res_from_table = sup_obj.table("support_tickets").select(
        "*, profiles(full_name, email)"
    ).order("created_at", desc=True).execute()

    return {
        "message": "Tickets fetched successfully",
        "tickets": res_from_table.data
    }
#update ticket status
@fastapi_obj.post("/admin_update_ticket_status")
def admin_update_ticket_status(incoming_data: dict):

    res_from_table = sup_obj.table("support_tickets").update({
        "ticket_status": incoming_data["ticket_status"]
    }).eq(
        "id", incoming_data["ticket_id"]
    ).select("*").execute()

    if res_from_table.data:
        return {
            "message": "Ticket status updated successfully"
        }

    return {
        "message": "Unable to update ticket status"
    }
#get docs
@fastapi_obj.get("/admin_get_documents")
def admin_get_documents():

    res_from_table = sup_obj.table("knowledge_documents").select(
        "*"
    ).order("created_at", desc=True).execute()

    return {
        "message": "Documents fetched successfully",
        "documents": res_from_table.data
    }
#agent execution logs
@fastapi_obj.get("/admin_agent_logs")
def admin_agent_logs():

    res_from_table = sup_obj.table("agent_execution_logs").select(
        "*, profiles(full_name, email)"
    ).order("created_at", desc=True).execute()

    return {
        "message": "Agent logs fetched successfully",
        "logs": res_from_table.data
    }
#get agent stats
@fastapi_obj.get("/admin_agent_stats")
def admin_agent_stats():

    total_logs = sup_obj.table("agent_execution_logs").select(
        "id", count="exact"
    ).execute()

    success_logs = sup_obj.table("agent_execution_logs").select(
        "id", count="exact"
    ).eq("execution_status", "success").execute()

    failed_logs = sup_obj.table("agent_execution_logs").select(
        "id", count="exact"
    ).eq("execution_status", "failed").execute()

    return {
        "total_executions": total_logs.count or 0,
        "successful_executions": success_logs.count or 0,
        "failed_executions": failed_logs.count or 0
    }
#upload pdf to supabase storage
@fastapi_obj.post("/admin_upload_document")
def admin_upload_document(
    file: UploadFile = File(...),
    uploaded_by: str = Form(...)
):

    if not file.filename.lower().endswith(".pdf"):
        return {"message": "Only PDF files are allowed"}

    file_name = str(uuid.uuid4())[:8] + "_" + file.filename

    file_data = file.file.read()

    sup_obj.storage.from_("knowledge-base").upload(
        file_name,
        file_data,
        {"content-type": "application/pdf"}
    )

    file_url = sup_obj.storage.from_("knowledge-base").get_public_url(
        file_name
    )

    res_from_table = sup_obj.table("knowledge_documents").insert({
        "document_name": file.filename,
        "document_type": "pdf",
        "file_path": file_url,
        "chroma_collection": "customer_support",
        "upload_status": "pending",
        "uploaded_by": uploaded_by
    }).execute()

    if res_from_table.data:
        return {"message": "Document uploaded successfully"}

    return {"message": "Unable to upload document"}
#del doc admin
@fastapi_obj.post("/admin_delete_document")
def admin_delete_document(incoming_data: dict):

    document_id = incoming_data["document_id"]

    document_res = sup_obj.table("knowledge_documents").select(
        "*"
    ).eq("id", document_id).execute()

    if not document_res.data:
        return {"message": "Document not found"}

    document = document_res.data[0]

    file_name = document["file_path"].split("/")[-1]

    sup_obj.storage.from_("knowledge-base").remove([
        file_name
    ])

    res_from_table = sup_obj.table("knowledge_documents").delete().eq(
        "id", document_id
    ).execute()

    if res_from_table.data:
        return {"message": "Document deleted successfully"}

    return {"message": "Unable to delete document"}
#support tickets
@fastapi_obj.post("/create_ticket")
def create_ticket(incoming_data: dict):

    ticket_number = "TKT-" + str(uuid.uuid4())[:8].upper()

    res_from_table = sup_obj.table("support_tickets").insert({
        "ticket_number": ticket_number,
        "customer_id": incoming_data["user_id"],
        "order_id": incoming_data["order_id"],
        "subject": incoming_data["subject"],
        "category": incoming_data["category"],
        "description": incoming_data["description"],
        "priority": incoming_data["priority"],
        "ticket_status": "open"
    }).execute()

    if res_from_table.data:
        return {
            "message": "Ticket created successfully",
            "ticket_number": ticket_number
        }

    return {"message": "Unable to create ticket"}

#get customer tickets
@fastapi_obj.get("/get_tickets/{user_id}")
def get_tickets(user_id: str):

    res_from_table = sup_obj.table("support_tickets").select("*").eq(
        "customer_id", user_id
    ).order("created_at", desc=True).execute()

    return {
        "message": "Tickets fetched successfully",
        "tickets": res_from_table.data
    }

#send ticket
@fastapi_obj.post("/send_ticket_message")
def send_ticket_message(incoming_data: dict):

    res_from_table = sup_obj.table("ticket_messages").insert({
        "ticket_id": incoming_data["ticket_id"],
        "sender_id": incoming_data["sender_id"],
        "message": incoming_data["message"]
    }).execute()

    if res_from_table.data:
        return {"message": "Message sent successfully"}

    return {"message": "Unable to send message"}

#get ticket msgs
@fastapi_obj.get("/get_ticket_messages/{ticket_id}")
def get_ticket_messages(ticket_id: str):

    res_from_table = sup_obj.table("ticket_messages").select("*").eq(
        "ticket_id", ticket_id
    ).order("created_at", desc=False).execute()

    return {
        "message": "Messages fetched successfully",
        "messages": res_from_table.data
    }
#update profile
@fastapi_obj.post("/update_profile")
def update_profile(incoming_data: dict):

    res_from_table = sup_obj.table("profiles").update({
        "full_name": incoming_data["full_name"],
        "phone": incoming_data["phone"]
    }).eq("id", incoming_data["user_id"]).execute()

    if res_from_table.data:
        return {"message": "Profile updated successfully"}

    return {"message": "Unable to update profile"}

#get orders
@fastapi_obj.get("/get_orders/{user_id}")
def get_orders(user_id: str):

    res_from_table = sup_obj.table("orders").select("*").eq(
        "customer_id", user_id
    ).order(
        "created_at", desc=True
    ).execute()

    return {
        "message": "Orders fetched successfully",
        "orders": res_from_table.data
    }
#get order items
@fastapi_obj.get("/get_order_items/{order_id}")
def get_order_items(order_id: str):

    res_from_table = sup_obj.table("order_items").select("*").eq(
        "order_id", order_id
    ).execute()

    return {
        "message": "Order items fetched successfully",
        "items": res_from_table.data
    }
#cancel order
@fastapi_obj.post("/cancel_order")
def cancel_order(incoming_data: dict):

    order_id = incoming_data["order_id"]
    user_id = incoming_data["user_id"]

    order_res = sup_obj.table("orders").select("*").eq(
        "id", order_id
    ).eq("customer_id", user_id).execute()

    if not order_res.data:
        return {"message": "Order not found"}

    order = order_res.data[0]

    if order["order_status"] in ["shipped", "delivered", "cancelled"]:
        return {"message": "This order cannot be cancelled"}

    res_from_table = sup_obj.table("orders").update({
        "order_status": "cancelled"
    }).eq("id", order_id).execute()

    return {"message": "Order cancelled successfully"}

# create return request
@fastapi_obj.post("/create_return_request")
def create_return_request(incoming_data: dict):

    user_id = incoming_data["user_id"]
    order_id = incoming_data["order_id"]
    order_item_id = incoming_data["order_item_id"]

    # Check whether the order belongs to the customer
    order_res = sup_obj.table("orders").select("*").eq(
        "id", order_id
    ).eq(
        "customer_id", user_id
    ).execute()

    if not order_res.data:
        return {"message": "Order not found"}

    order = order_res.data[0]

    # Only delivered orders are eligible
    if order["order_status"] != "delivered":
        return {"message": "Only delivered orders are eligible for returns"}

    # Check whether the item belongs to this order
    item_res = sup_obj.table("order_items").select("*").eq(
        "id", order_item_id
    ).eq(
        "order_id", order_id
    ).execute()

    if not item_res.data:
        return {"message": "Order item not found"}

    return_number = "RET-" + str(uuid.uuid4())[:8].upper()

    res_from_table = sup_obj.table("return_requests").insert({
        "return_number": return_number,
        "order_id": order_id,
        "customer_id": user_id,
        "order_item_id": order_item_id,
        "reason": incoming_data["reason"],
        "description": incoming_data["description"],
        "return_status": "pending"
    }).execute()

    if res_from_table.data:
        return {
            "message": "Return request created successfully",
            "return_number": return_number
        }

    return {"message": "Unable to create return request"}
#make payment
@fastapi_obj.post("/make_payment")
def make_payment(incoming_data: dict):

    order_id = incoming_data["order_id"]
    payment_method = incoming_data["payment_method"]

    order_res = sup_obj.table("orders").select("*").eq(
        "id", order_id
    ).execute()

    if not order_res.data:

        return {
            "message": "Order not found"
        }

    order = order_res.data[0]

    existing_payment = sup_obj.table("payments").select("*").eq(
        "order_id", order_id
    ).eq(
        "payment_status", "success"
    ).execute()

    if existing_payment.data:

        return {
            "message": "Payment already completed"
        }

    payment_reference = "PAY-" + str(uuid.uuid4())[:8].upper()

    payment_res = sup_obj.table("payments").insert({

        "order_id": order_id,
        "payment_reference": payment_reference,
        "amount": order["total_amount"],
        "payment_method": payment_method,
        "payment_status": "success"

    }).execute()

    sup_obj.table("orders").update({
        "order_status": "processing"
    }).eq(
        "id", order_id
    ).execute()

    return {
        "message": "Payment successful",
        "payment_reference": payment_reference,
        "amount": order["total_amount"]
    }
#place order
@fastapi_obj.post("/place_order")
def place_order(incoming_data: dict):

    user_id = incoming_data["user_id"]
    shipping_address = incoming_data["shipping_address"]

    cart_res = sup_obj.table("cart_items").select(
        "*, products(*)"
    ).eq(
        "customer_id", user_id
    ).execute()

    if not cart_res.data:
        return {
            "message": "Your cart is empty"
        }

    total_amount = 0

    for item in cart_res.data:

        product = item["products"]

        if item["quantity"] > product["stock_quantity"]:
            return {
                "message": f"Insufficient stock for {product['name']}"
            }

        total_amount += float(product["price"]) * item["quantity"]

    order_number = "ORD-" + str(uuid.uuid4())[:8].upper()

    order_res = sup_obj.table("orders").insert({
        "order_number": order_number,
        "customer_id": user_id,
        "total_amount": total_amount,
        "order_status": "pending",
        "shipping_address": shipping_address
    }).execute()

    order_id = order_res.data[0]["id"]

    for item in cart_res.data:

        product = item["products"]

        sup_obj.table("order_items").insert({
            "order_id": order_id,
            "product_id": product["id"],
            "product_name": product["name"],
            "quantity": item["quantity"],
            "unit_price": product["price"],
            "subtotal": float(product["price"]) * item["quantity"]
        }).execute()

    sup_obj.table("cart_items").delete().eq(
        "customer_id", user_id
    ).execute()

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "order_number": order_number,
        "total_amount": total_amount
    }
#get cart
@fastapi_obj.get("/get_cart/{user_id}")
def get_cart(user_id: str):

    res_from_table = sup_obj.table("cart_items").select(
        "*, products(*)"
    ).eq(
        "customer_id", user_id
    ).execute()

    return {
        "message": "Cart fetched successfully",
        "cart": res_from_table.data
    }
#update cart
@fastapi_obj.post("/update_cart")
def update_cart(incoming_data: dict):

    res_from_table = sup_obj.table("cart_items").update({
        "quantity": incoming_data["quantity"]
    }).eq(
        "id", incoming_data["cart_id"]
    ).execute()

    return {
        "message": "Cart updated successfully"
    }
#remove caret
@fastapi_obj.post("/remove_from_cart")
def remove_from_cart(incoming_data: dict):

    res_from_table = sup_obj.table("cart_items").delete().eq(
        "id", incoming_data["cart_id"]
    ).execute()

    return {
        "message": "Product removed from cart"
    }
#Add to cart
@fastapi_obj.post("/add_to_cart")
def add_to_cart(incoming_data: dict):

    user_id = incoming_data["user_id"]
    product_id = incoming_data["product_id"]

    existing_item = sup_obj.table("cart_items").select("*").eq(
        "customer_id", user_id
    ).eq(
        "product_id", product_id
    ).execute()

    if existing_item.data:

        current_quantity = existing_item.data[0]["quantity"]

        res_from_table = sup_obj.table("cart_items").update({
            "quantity": current_quantity + 1
        }).eq(
            "id", existing_item.data[0]["id"]
        ).execute()

    else:

        res_from_table = sup_obj.table("cart_items").insert({
            "customer_id": user_id,
            "product_id": product_id,
            "quantity": 1
        }).execute()

    return {
        "message": "Product added to cart"
    }
#products
@fastapi_obj.get("/get_products")
def get_products():

    res_from_table = sup_obj.table("products").select("*").eq(
        "is_available", True
    ).execute()

    if res_from_table.data:

        return {
            "message": "Products fetched successfully",
            "products": res_from_table.data
        }

    return {
        "message": "No products available",
        "products": []
    }

@fastapi_obj.get("/get_profile/{user_id}")
def get_profile(user_id: str):

    res_from_table = sup_obj.table("profiles").select("*").eq(
        "id", user_id
    ).execute()

    if res_from_table.data:
        return {
            "message": "Profile found",
            "user": res_from_table.data[0]
        }

    return {
        "message": "User not found"
    }


@fastapi_obj.post("/registration")
def reg__(incoming_data_from_reg_form: dict):

    print(incoming_data_from_reg_form)

    existing_user = sup_obj.table("profiles").select("*").eq(
        "email", incoming_data_from_reg_form["email"]
    ).execute()

    if existing_user.data:
        return {
            "message": "Email already registered"
        }

    res_from_table = sup_obj.table("profiles").insert({
        "full_name": incoming_data_from_reg_form["full_name"],
        "email": incoming_data_from_reg_form["email"],
        "password": incoming_data_from_reg_form["password"],
        "role": incoming_data_from_reg_form["role"],
        "phone": incoming_data_from_reg_form["phone"]
    }).execute()

    print(res_from_table)

    if res_from_table.data:
        return {
            "message": "Successfully registered"
        }

    return {
        "message": "Registration failed"
    }

@fastapi_obj.post("/login")
def login__(incoming_data_from_login_form: dict):

    print(incoming_data_from_login_form)

    res_from_table = sup_obj.table("profiles").select("*").eq(
        "email", incoming_data_from_login_form["email"]
    ).eq(
        "password", incoming_data_from_login_form["password"]
    ).eq(
        "role", incoming_data_from_login_form["role"]
    ).execute()

    print(res_from_table)

    if res_from_table.data:

        return {
            "message": "Login successful",
            "user": res_from_table.data[0]
        }

    return {
        "message": "Invalid email, password or role"
    }