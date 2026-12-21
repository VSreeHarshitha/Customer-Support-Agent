from ai_agent.tools import create_support_ticket

print("\n========== SUPPORT TICKET TOOL TEST ==========")

ticket_result = create_support_ticket.invoke({
    "user_id": "cd4c579c-a35e-4f4f-9867-0bfb319bd603",
    "order_id": "c098898a-e825-4911-8d8d-91ba29fdca6f",
    "subject": "Order delivery issue",
    "category": "Delivery",
    "description": "My order has not arrived yet.",
    "priority": "medium"
})

print(ticket_result)