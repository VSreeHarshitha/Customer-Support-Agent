import streamlit as st
import requests

st.set_page_config(
    page_title="Admin Dashboard",
    layout="wide"
)

user_id = st.query_params.get("user_id")

if not user_id:
    st.error("Please login first")
    st.stop()

res_from_be = requests.get(
    f"http://127.0.0.1:8000/get_profile/{user_id}"
)

main_res = res_from_be.json()

if main_res["message"] != "Profile found":
    st.error("Admin not found")
    st.stop()

user_data = main_res["user"]

if user_data["role"] != "admin":
    st.error("Access denied")
    st.stop()


st.sidebar.title("Admin Panel")

st.sidebar.write(
    "Welcome", user_data["full_name"]
)

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Product Management",
        "Order Management",
        "Customer Management",
        "Returns & Exchanges",
        "Support Tickets",
        "AI Agent Monitoring",
        "Knowledge Base"
    ]
)

if st.sidebar.button("Logout"):

    st.query_params.clear()

    st.switch_page("app.py")


# ---------------- DASHBOARD OVERVIEW ----------------

if menu == "Dashboard":

    st.title("Admin Dashboard")

    st.write(
        "Welcome back,", user_data["full_name"]
    )

    res_from_be = requests.get(
        "http://127.0.0.1:8000/admin_dashboard_stats"
    )

    if res_from_be.status_code == 200:

        stats = res_from_be.json()

        st.subheader("Dashboard Statistics")

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Total Customers",
                stats["total_customers"]
            )

        with col2:

            st.metric(
                "Total Products",
                stats["total_products"]
            )

        with col3:

            st.metric(
                "Total Orders",
                stats["total_orders"]
            )

        with col4:

            st.metric(
                "Total Revenue",
                f"₹{stats['total_revenue']:.2f}"
            )

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Pending Orders",
                stats["pending_orders"]
            )

        with col2:

            st.metric(
                "Open Tickets",
                stats["open_tickets"]
            )

        with col3:

            st.metric(
                "Pending Returns",
                stats["pending_returns"]
            )

        with col4:

            st.metric(
                "Pending Exchanges",
                stats["pending_exchanges"]
            )

    else:

        st.error("Unable to fetch dashboard statistics")


    # RECENT ORDERS

    st.divider()

    st.subheader("Recent Orders")

    orders_res = requests.get(
        "http://127.0.0.1:8000/admin_recent_orders"
    )

    if orders_res.status_code == 200:

        orders = orders_res.json()["orders"]

        if orders:

            for order in orders:

                st.write(
                    f"**{order['order_number']}**"
                )

                st.write(
                    "Customer:",
                    order["profiles"]["full_name"]
                )

                st.write(
                    "Amount: ₹",
                    order["total_amount"]
                )

                st.write(
                    "Status:",
                    order["order_status"].upper()
                )

                st.divider()

        else:

            st.info("No recent orders")


    # RECENT CUSTOMERS

    st.subheader("Recent Customers")

    customers_res = requests.get(
        "http://127.0.0.1:8000/admin_recent_customers"
    )

    if customers_res.status_code == 200:

        customers = customers_res.json()["customers"]

        if customers:

            for customer in customers:

                st.write(
                    customer["full_name"],
                    "-",
                    customer["email"]
                )

        else:

            st.info("No customers found")


    # RECENT SUPPORT TICKETS

    st.divider()

    st.subheader("Recent Support Tickets")

    tickets_res = requests.get(
        "http://127.0.0.1:8000/admin_recent_tickets"
    )

    if tickets_res.status_code == 200:

        tickets = tickets_res.json()["tickets"]

        if tickets:

            for ticket in tickets:

                st.write(
                    "Ticket:",
                    ticket["ticket_number"]
                )

                st.write(
                    "Subject:",
                    ticket["subject"]
                )

                st.write(
                    "Customer:",
                    ticket["profiles"]["full_name"]
                )

                st.write(
                    "Status:",
                    ticket["ticket_status"].upper()
                )

                st.divider()

        else:

            st.info("No recent tickets")


# ---------------- product management ----------------
elif menu == "Product Management":

    st.title("Product Management")

    tab1, tab2, tab3 = st.tabs([
        "Add Product",
        "View Products",
        "Update / Delete Product"
    ])

    # ---------------- ADD PRODUCT ----------------

    with tab1:

        st.subheader("Add New Product")

        with st.form("AddProductForm"):

            name = st.text_input("Product Name")

            description = st.text_area("Description")

            price = st.number_input(
                "Price",
                min_value=1.0
            )

            category = st.text_input("Category")

            image_url = st.text_input("Product Image URL")

            stock_quantity = st.number_input(
                "Stock Quantity",
                min_value=0,
                step=1
            )

            submit_product = st.form_submit_button("Add Product")

            if submit_product:

                if name and description and category:

                    payload = {
                        "name": name,
                        "description": description,
                        "price": price,
                        "category": category,
                        "image_url": image_url,
                        "stock_quantity": stock_quantity
                    }

                    res_from_be = requests.post(
                        "http://127.0.0.1:8000/admin_add_product",
                        json=payload
                    )

                    main_res = res_from_be.json()

                    if main_res["message"] == "Product added successfully":

                        st.success(main_res["message"])

                    else:

                        st.error(main_res["message"])

                else:

                    st.warning("Please fill all required fields")


    # ---------------- VIEW PRODUCTS ----------------

    with tab2:

        st.subheader("Available Products")

        res_from_be = requests.get(
            "http://127.0.0.1:8000/get_products"
        )

        if res_from_be.status_code == 200:

            products = res_from_be.json()["products"]

            if products:

                for product in products:

                    st.divider()

                    col1, col2 = st.columns([1, 3])

                    with col1:

                        if product["image_url"]:

                            st.image(
                                product["image_url"],
                                width=150
                            )

                    with col2:

                        st.subheader(product["name"])

                        st.write(product["description"])

                        st.write("Price: ₹", product["price"])

                        st.write("Category:", product["category"])

                        st.write("Stock:", product["stock_quantity"])

                        st.write(
                            "Availability:",
                            "Available" if product["is_available"] else "Unavailable"
                        )

            else:

                st.info("No products available")

        else:

            st.error("Unable to fetch products")


    # ---------------- UPDATE / DELETE PRODUCT ----------------

    with tab3:

        st.subheader("Manage Existing Products")

        res_from_be = requests.get(
            "http://127.0.0.1:8000/get_products"
        )

        if res_from_be.status_code == 200:

            products = res_from_be.json()["products"]

            if products:

                product_options = {
                    product["name"]: product
                    for product in products
                }

                selected_product = st.selectbox(
                    "Select Product",
                    list(product_options.keys())
                )

                product = product_options[selected_product]

                with st.form("UpdateProductForm"):

                    name = st.text_input(
                        "Product Name",
                        value=product["name"]
                    )

                    description = st.text_area(
                        "Description",
                        value=product["description"] or ""
                    )

                    price = st.number_input(
                        "Price",
                        min_value=0.0,
                        value=float(product["price"])
                    )

                    category = st.text_input(
                        "Category",
                        value=product["category"] or ""
                    )

                    image_url = st.text_input(
                        "Image URL",
                        value=product["image_url"] or ""
                    )

                    stock_quantity = st.number_input(
                        "Stock Quantity",
                        min_value=0,
                        value=product["stock_quantity"]
                    )

                    is_available = st.checkbox(
                        "Product Available",
                        value=product["is_available"]
                    )

                    update_product = st.form_submit_button(
                        "Update Product"
                    )

                    if update_product:

                        payload = {
                            "product_id": product["id"],
                            "name": name,
                            "description": description,
                            "price": price,
                            "category": category,
                            "image_url": image_url,
                            "stock_quantity": stock_quantity,
                            "is_available": is_available
                        }

                        res_from_be = requests.post(
                            "http://127.0.0.1:8000/admin_update_product",
                            json=payload
                        )

                        main_res = res_from_be.json()

                        if main_res["message"] == "Product updated successfully":

                            st.success(main_res["message"])

                            st.rerun()

                        else:

                            st.error(main_res["message"])


                st.divider()

                if st.button(
                    "Delete Selected Product",
                    key=f"delete_{product['id']}"
                ):

                    payload = {
                        "product_id": product["id"]
                    }

                    res_from_be = requests.post(
                        "http://127.0.0.1:8000/admin_delete_product",
                        json=payload
                    )

                    main_res = res_from_be.json()

                    if main_res["message"] == "Product deleted successfully":

                        st.success(main_res["message"])

                        st.rerun()

                    else:

                        st.error(main_res["message"])

            else:

                st.info("No products available")
# ---------------- order management ----------------

elif menu == "Order Management":

    st.title("Order Management")

    res_from_be = requests.get(
        "http://127.0.0.1:8000/admin_get_orders"
    )

    if res_from_be.status_code == 200:

        orders = res_from_be.json()["orders"]

        if orders:

            search_order = st.text_input(
                "Search Order Number"
            )

            if search_order:

                orders = [
                    order for order in orders
                    if search_order.lower() in order["order_number"].lower()
                ]

            if orders:

                for order in orders:

                    st.divider()

                    st.subheader(order["order_number"])

                    col1, col2, col3 = st.columns(3)

                    with col1:

                        st.write("Customer:")
                        st.write(order["profiles"]["full_name"])

                        st.write("Email:")
                        st.write(order["profiles"]["email"])

                    with col2:

                        st.write("Order Date:")
                        st.write(order["created_at"][:10])

                        st.write("Amount:")
                        st.write(f"₹{order['total_amount']}")

                    with col3:

                        st.write("Status:")
                        st.write(order["order_status"].upper())

                    st.write("Shipping Address:")
                    st.write(order["shipping_address"])

                    # VIEW ORDER ITEMS

                    if st.button(
                        "View Order Details",
                        key=f"view_{order['id']}"
                    ):

                        items_res = requests.get(
                            f"http://127.0.0.1:8000/admin_get_order_items/{order['id']}"
                        )

                        if items_res.status_code == 200:

                            items = items_res.json()["items"]

                            st.write("### Ordered Products")

                            for item in items:

                                st.write(
                                    f"{item['product_name']} × {item['quantity']}"
                                )

                                st.write(
                                    f"Unit Price: ₹{item['unit_price']}"
                                )

                                st.write(
                                    f"Subtotal: ₹{item['subtotal']}"
                                )

                    # UPDATE ORDER STATUS

                    status_options = [
                        "pending",
                        "processing",
                        "shipped",
                        "delivered",
                        "cancelled"
                    ]

                    selected_status = st.selectbox(
                        "Update Order Status",
                        status_options,
                        index=status_options.index(order["order_status"]),
                        key=f"status_{order['id']}"
                    )

                    if st.button(
                        "Update Status",
                        key=f"update_{order['id']}"
                    ):

                        payload = {
                            "order_id": order["id"],
                            "order_status": selected_status
                        }

                        update_res = requests.post(
                            "http://127.0.0.1:8000/admin_update_order_status",
                            json=payload
                        )

                        main_res = update_res.json()

                        if main_res["message"] == "Order status updated successfully":

                            st.success(main_res["message"])

                            st.rerun()

                        else:

                            st.error(main_res["message"])

            else:

                st.info("No matching orders found.")

        else:

            st.info("No orders available.")

    else:

        st.error("Unable to fetch orders")

# ---------------- customer management ----------------

elif menu == "Customer Management":

    st.title("Customer Management")


# ---------------- returns and exchanges ----------------
elif menu == "Returns & Exchanges":

    st.title("Returns & Exchanges Management")

    tab1, tab2 = st.tabs([
        "Return Requests",
        "Exchange Requests"
    ])

    # ---------------- RETURN REQUESTS ----------------

    with tab1:

        st.subheader("Customer Return Requests")

        res_from_be = requests.get(
            "http://127.0.0.1:8000/admin_get_returns"
        )

        if res_from_be.status_code == 200:

            returns = res_from_be.json()["returns"]

            if returns:

                for request in returns:

                    st.divider()

                    st.subheader(request["return_number"])

                    st.write(
                        "Customer:",
                        request["profiles"]["full_name"]
                    )

                    st.write(
                        "Email:",
                        request["profiles"]["email"]
                    )

                    st.write(
                        "Order Number:",
                        request["orders"]["order_number"]
                    )

                    st.write(
                        "Reason:",
                        request["reason"]
                    )

                    st.write(
                        "Description:",
                        request["description"]
                    )

                    st.write(
                        "Current Status:",
                        request["return_status"].upper()
                    )

                    return_status = st.selectbox(
                        "Update Return Status",
                        ["pending", "approved", "rejected", "completed"],
                        index=[
                            "pending",
                            "approved",
                            "rejected",
                            "completed"
                        ].index(request["return_status"]),
                        key=f"return_status_{request['id']}"
                    )

                    if st.button(
                        "Update Return",
                        key=f"update_return_{request['id']}"
                    ):

                        payload = {
                            "return_id": request["id"],
                            "return_status": return_status
                        }

                        update_res = requests.post(
                            "http://127.0.0.1:8000/admin_update_return",
                            json=payload
                        )

                        main_res = update_res.json()

                        if main_res["message"] == "Return status updated successfully":

                            st.success(main_res["message"])

                            st.rerun()

                        else:

                            st.error(main_res["message"])

            else:

                st.info("No return requests available.")

        else:

            st.error("Unable to fetch return requests")


    # ---------------- EXCHANGE REQUESTS ----------------

    with tab2:

        st.subheader("Customer Exchange Requests")

        res_from_be = requests.get(
            "http://127.0.0.1:8000/admin_get_exchanges"
        )

        if res_from_be.status_code == 200:

            exchanges = res_from_be.json()["exchanges"]

            if exchanges:

                for request in exchanges:

                    st.divider()

                    st.subheader(request["exchange_number"])

                    st.write(
                        "Customer:",
                        request["profiles"]["full_name"]
                    )

                    st.write(
                        "Email:",
                        request["profiles"]["email"]
                    )

                    st.write(
                        "Order Number:",
                        request["orders"]["order_number"]
                    )

                    st.write(
                        "Reason:",
                        request["reason"]
                    )

                    st.write(
                        "Description:",
                        request["description"]
                    )

                    st.write(
                        "Current Status:",
                        request["exchange_status"].upper()
                    )

                    exchange_status = st.selectbox(
                        "Update Exchange Status",
                        ["pending", "approved", "rejected", "completed"],
                        index=[
                            "pending",
                            "approved",
                            "rejected",
                            "completed"
                        ].index(request["exchange_status"]),
                        key=f"exchange_status_{request['id']}"
                    )

                    if st.button(
                        "Update Exchange",
                        key=f"update_exchange_{request['id']}"
                    ):

                        payload = {
                            "exchange_id": request["id"],
                            "exchange_status": exchange_status
                        }

                        update_res = requests.post(
                            "http://127.0.0.1:8000/admin_update_exchange",
                            json=payload
                        )

                        main_res = update_res.json()

                        if main_res["message"] == "Exchange status updated successfully":

                            st.success(main_res["message"])

                            st.rerun()

                        else:

                            st.error(main_res["message"])

            else:

                st.info("No exchange requests available.")

        else:

            st.error("Unable to fetch exchange requests")


# ---------------- support tickets ----------------
elif menu == "Support Tickets":

    st.title("Support Ticket Management")

    res_from_be = requests.get(
        "http://127.0.0.1:8000/admin_get_tickets"
    )

    if res_from_be.status_code == 200:

        tickets = res_from_be.json()["tickets"]

        if tickets:

            status_filter = st.selectbox(
                "Filter Tickets",
                ["All", "open", "in_progress", "resolved", "closed"]
            )

            if status_filter != "All":

                tickets = [
                    ticket for ticket in tickets
                    if ticket["ticket_status"] == status_filter
                ]

            for ticket in tickets:

                st.divider()

                st.subheader(ticket["ticket_number"])

                st.write(
                    "Customer:",
                    ticket["profiles"]["full_name"]
                )

                st.write(
                    "Email:",
                    ticket["profiles"]["email"]
                )

                st.write("Subject:", ticket["subject"])

                st.write("Category:", ticket["category"])

                st.write("Priority:", ticket["priority"].upper())

                st.write("Description:", ticket["description"])

                st.write(
                    "Current Status:",
                    ticket["ticket_status"].upper()
                )

                # VIEW CONVERSATION

                messages_res = requests.get(
                    f"http://127.0.0.1:8000/get_ticket_messages/{ticket['id']}"
                )

                if messages_res.status_code == 200:

                    messages = messages_res.json()["messages"]

                    st.write("### Conversation")

                    if messages:

                        for message in messages:

                            if message["sender_id"] == user_id:

                                st.write("**Admin:**")

                            else:

                                st.write("**Customer:**")

                            st.write(message["message"])

                    else:

                        st.info("No messages yet.")

                # REPLY TO CUSTOMER

                reply = st.text_input(
                    "Reply to Customer",
                    key=f"admin_reply_{ticket['id']}"
                )

                if st.button(
                    "Send Reply",
                    key=f"send_admin_reply_{ticket['id']}"
                ):

                    if reply:

                        payload = {
                            "ticket_id": ticket["id"],
                            "sender_id": user_id,
                            "message": reply
                        }

                        reply_res = requests.post(
                            "http://127.0.0.1:8000/send_ticket_message",
                            json=payload
                        )

                        main_res = reply_res.json()

                        if main_res["message"] == "Message sent successfully":

                            st.success("Reply sent successfully!")

                            st.rerun()

                        else:

                            st.error("Unable to send reply")

                    else:

                        st.warning("Please enter a reply.")

                # UPDATE TICKET STATUS

                status_options = [
                    "open",
                    "in_progress",
                    "resolved",
                    "closed"
                ]

                selected_status = st.selectbox(
                    "Update Ticket Status",
                    status_options,
                    index=status_options.index(ticket["ticket_status"]),
                    key=f"admin_status_{ticket['id']}"
                )

                if st.button(
                    "Update Status",
                    key=f"update_ticket_{ticket['id']}"
                ):

                    payload = {
                        "ticket_id": ticket["id"],
                        "ticket_status": selected_status
                    }

                    update_res = requests.post(
                        "http://127.0.0.1:8000/admin_update_ticket_status",
                        json=payload
                    )

                    main_res = update_res.json()

                    if main_res["message"] == "Ticket status updated successfully":

                        st.success(main_res["message"])

                        st.rerun()

                    else:

                        st.error(main_res["message"])

        else:

            st.info("No support tickets available.")

    else:

        st.error("Unable to fetch support tickets")


# ---------------- ai agent monitoring ----------------
elif menu == "AI Agent Monitoring":

    st.title("AI Agent Monitoring")

    # ---------------- AGENT STATISTICS ----------------

    res_from_be = requests.get(
        "http://127.0.0.1:8000/admin_agent_stats"
    )

    if res_from_be.status_code == 200:

        stats = res_from_be.json()

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Total Executions",
                stats["total_executions"]
            )

        with col2:

            st.metric(
                "Successful Executions",
                stats["successful_executions"]
            )

        with col3:

            st.metric(
                "Failed Executions",
                stats["failed_executions"]
            )

    # ---------------- EXECUTION LOGS ----------------

    st.divider()

    st.subheader("Agent Execution Logs")

    res_from_be = requests.get(
        "http://127.0.0.1:8000/admin_agent_logs"
    )

    if res_from_be.status_code == 200:

        logs = res_from_be.json()["logs"]

        if logs:

            status_filter = st.selectbox(
                "Filter by Execution Status",
                ["All", "success", "failed"]
            )

            if status_filter != "All":

                logs = [
                    log for log in logs
                    if log["execution_status"] == status_filter
                ]

            for log in logs:

                st.divider()

                st.subheader(log["tool_name"])

                st.write(
                    "Customer:",
                    log["profiles"]["full_name"] if log["profiles"] else "Unknown"
                )

                st.write(
                    "User Query:",
                    log["user_query"]
                )

                st.write(
                    "Execution Status:",
                    log["execution_status"].upper()
                )

                st.write(
                    "Execution Time:",
                    log["execution_time"]
                )

                with st.expander("View Execution Details"):

                    st.write("Execution Result:")

                    st.write(log["execution_result"])

                    st.write("Error Message:")

                    st.write(log["error_message"])

                    st.write("Created At:")

                    st.write(log["created_at"])

        else:

            st.info("No agent execution logs available yet.")

    else:

        st.error("Unable to fetch agent execution logs")
# ---------------- knowledgebase ----------------
elif menu == "Knowledge Base":

    st.title("Knowledge Base Management")

    tab1, tab2 = st.tabs([
        "Upload Document",
        "View Documents"
    ])

    # ---------------- UPLOAD DOCUMENT ----------------

    with tab1:

        st.subheader("Upload Knowledge Base PDF")

        uploaded_file = st.file_uploader(
            "Choose PDF Document",
            type=["pdf"]
        )

        if uploaded_file:

            st.write("Selected File:", uploaded_file.name)

            if st.button("Upload Document"):

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                }

                data = {
                    "uploaded_by": user_id
                }

                res_from_be = requests.post(
                    "http://127.0.0.1:8000/admin_upload_document",
                    files=files,
                    data=data
                )

                main_res = res_from_be.json()

                if main_res["message"] == "Document uploaded successfully":

                    st.success("Document uploaded successfully!")

                else:

                    st.error(main_res["message"])


    # ---------------- VIEW DOCUMENTS ----------------

    with tab2:

        st.subheader("Uploaded Documents")

        res_from_be = requests.get(
            "http://127.0.0.1:8000/admin_get_documents"
        )

        if res_from_be.status_code == 200:

            documents = res_from_be.json()["documents"]

            if documents:

                for document in documents:

                    st.divider()

                    st.subheader(document["document_name"])

                    st.write(
                        "Document Type:",
                        document["document_type"]
                    )

                    st.write(
                        "Upload Status:",
                        document["upload_status"].upper()
                    )

                    st.write(
                        "Uploaded On:",
                        document["created_at"][:10]
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        st.link_button(
                            "View PDF",
                            document["file_path"]
                        )

                    with col2:

                        if st.button(
                            "Delete Document",
                            key=f"delete_doc_{document['id']}"
                        ):

                            payload = {
                                "document_id": document["id"]
                            }

                            delete_res = requests.post(
                                "http://127.0.0.1:8000/admin_delete_document",
                                json=payload
                            )

                            main_res = delete_res.json()

                            if main_res["message"] == "Document deleted successfully":

                                st.success("Document deleted successfully!")

                                st.rerun()

                            else:

                                st.error(main_res["message"])

            else:

                st.info("No documents uploaded yet.")

        else:

            st.error("Unable to fetch documents")
