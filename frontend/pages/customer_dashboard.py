import streamlit as st
import requests

st.set_page_config(
    page_title="Customer Dashboard",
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
    st.error("User not found")
    st.stop()

user_data = main_res["user"]


# ---------------- SIDEBAR ----------------
menu_options = [
    "Dashboard",
    "Products",
    "My Cart",
    "My Orders",
    "Returns & Exchanges",
    "Support Tickets",
    "AI Support Chatbot",
    "My Profile"
]

selected_menu = st.query_params.get("menu", "Dashboard")

if selected_menu not in menu_options:
    selected_menu = "Dashboard"

menu = st.sidebar.radio(
    "Navigation",
    menu_options,
    index=menu_options.index(selected_menu)
)


# ---------------- ORDER SUCCESS ----------------

if st.query_params.get("page") == "order_success":

    st.title("Order Placed Successfully!")

    st.success("Thank you for shopping with us!")

    st.subheader("Order Details")

    st.write(
        "Order Number:",
        st.query_params.get("order_number")
    )

    st.write(
        "Order ID:",
        st.query_params.get("order_id")
    )

    st.write(
        "Total Amount: ₹",
        st.query_params.get("amount")
    )

    if st.button("Continue Shopping"):

        st.query_params.clear()
        st.query_params["user_id"] = user_id

        st.rerun()


# ---------------- CHECKOUT ----------------

elif st.query_params.get("page") == "checkout":

    st.title("Checkout")

    st.subheader("Shipping Address")

    address = st.text_area(
        "Enter your complete delivery address",
        placeholder="House number, street, city, state, pincode"
    )

    st.subheader("Order Summary")

    res_from_be = requests.get(
        f"http://127.0.0.1:8000/get_cart/{user_id}"
    )

    if res_from_be.status_code == 200:

        main_res = res_from_be.json()

        cart_items = main_res["cart"]

        total_amount = 0

        if cart_items:

            for item in cart_items:

                product = item["products"]

                subtotal = float(product["price"]) * item["quantity"]

                total_amount += subtotal

                st.write(
                    f"{product['name']} × {item['quantity']} = ₹{subtotal:.2f}"
                )

            st.divider()

            st.subheader(f"Total Amount: ₹{total_amount:.2f}")

            col1, col2 = st.columns(2)

            with col1:

                if st.button("Back to Cart"):

                    st.query_params.clear()
                    st.query_params["user_id"] = user_id

                    st.rerun()

            with col2:

                if st.button("Place Order"):

                    if not address:

                        st.warning("Please enter your shipping address")

                    else:

                        payload = {
                            "user_id": user_id,
                            "shipping_address": address
                        }

                        res_from_be = requests.post(
                            "http://127.0.0.1:8000/place_order",
                            json=payload
                        )

                        if res_from_be.status_code == 200:

                            main_res = res_from_be.json()

                            if main_res["message"] == "Order placed successfully":

                                st.query_params.clear()

                                st.query_params["user_id"] = user_id
                                st.query_params["page"] = "order_success"
                                st.query_params["order_id"] = str(main_res["order_id"])
                                st.query_params["order_number"] = main_res["order_number"]
                                st.query_params["amount"] = str(main_res["total_amount"])

                                st.rerun()

                            else:

                                st.error(main_res["message"])

                        else:

                            st.error("Unable to place order")

        else:

            st.warning("Your cart is empty")

    else:

        st.error("Unable to fetch cart details")


# ---------------- DASHBOARD ----------------

elif menu == "Dashboard":

    st.title("Customer Dashboard")

    st.write(f"Welcome, {user_data['full_name']}!")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.info("Products")
        st.write("Explore our products")

        if st.button("Explore Products"):
            st.query_params.clear()
            st.query_params["user_id"] = user_id
            st.query_params["menu"] = "Products"
            st.rerun()

    with col2:

        st.info("My Orders")
        st.write("Track your orders")

        if st.button("View Orders"):
            st.query_params.clear()
            st.query_params["user_id"] = user_id
            st.query_params["menu"] = "My Orders"
            st.rerun()

    with col3:

        st.info("Customer Support")
        st.write("Get help with your queries")


# ---------------- PRODUCTS ----------------

elif menu == "Products":

    st.title("Our Products")

    res_from_be = requests.get(
        "http://127.0.0.1:8000/get_products"
    )

    if res_from_be.status_code == 200:

        main_res = res_from_be.json()

        products = main_res["products"]

        if products:

            cols = st.columns(3)

            for i, product in enumerate(products):

                with cols[i % 3]:

                    if product["image_url"]:

                        st.image(
                            product["image_url"],
                            use_container_width=True
                        )

                    st.subheader(product["name"])

                    st.write(product["description"])

                    st.write(f"Price: ₹{product['price']}")

                    st.write(
                        f"Available Stock: {product['stock_quantity']}"
                    )

                    if st.button(
                        "Add to Cart",
                        key=f"product_{product['id']}"
                    ):

                        payload = {
                            "user_id": user_id,
                            "product_id": product["id"]
                        }

                        res_from_be = requests.post(
                            "http://127.0.0.1:8000/add_to_cart",
                            json=payload
                        )

                        if res_from_be.status_code == 200:

                            st.success("Product added to cart!")

                        else:

                            st.error("Unable to add product to cart")

        else:

            st.info("No products available")

    else:

        st.error("Unable to fetch products")


# ---------------- MY CART ----------------

elif menu == "My Cart":

    st.title("My Shopping Cart")

    res_from_be = requests.get(
        f"http://127.0.0.1:8000/get_cart/{user_id}"
    )

    if res_from_be.status_code == 200:

        main_res = res_from_be.json()

        cart_items = main_res["cart"]

        if cart_items:

            total_amount = 0

            for item in cart_items:

                product = item["products"]

                cart_id = item["id"]
                quantity = item["quantity"]

                product_name = product["name"]
                price = float(product["price"])

                subtotal = price * quantity

                total_amount += subtotal

                st.divider()

                col1, col2, col3, col4 = st.columns(4)

                with col1:

                    if product["image_url"]:

                        st.image(
                            product["image_url"],
                            width=120
                        )

                with col2:

                    st.subheader(product_name)

                    st.write(f"Price: ₹{price}")

                with col3:

                    new_quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        max_value=max(1, product["stock_quantity"]),
                        value=quantity,
                        key=f"quantity_{cart_id}"
                    )

                    if new_quantity != quantity:

                        payload = {
                            "cart_id": cart_id,
                            "quantity": new_quantity
                        }

                        requests.post(
                            "http://127.0.0.1:8000/update_cart",
                            json=payload
                        )

                        st.rerun()

                with col4:

                    st.write(f"Subtotal: ₹{subtotal:.2f}")

                    if st.button(
                        "Remove",
                        key=f"remove_{cart_id}"
                    ):

                        payload = {
                            "cart_id": cart_id
                        }

                        requests.post(
                            "http://127.0.0.1:8000/remove_from_cart",
                            json=payload
                        )

                        st.success("Product removed")

                        st.rerun()

            st.divider()

            st.subheader(f"Total Amount: ₹{total_amount:.2f}")

            if st.button("Proceed to Checkout"):

                st.query_params.clear()
                st.query_params["user_id"] = user_id
                st.query_params["page"] = "checkout"

                st.rerun()

        else:

            st.info("Your cart is empty. Explore our products!")

            if st.button("Continue Shopping"):

                st.query_params.clear()
                st.query_params["user_id"] = user_id
                st.query_params["menu"] = "Products"

                st.rerun()

    else:

        st.error("Unable to fetch cart details")


# ---------------- MY ORDERS ----------------

elif menu == "My Orders":

    st.title("My Orders")

    res_from_be = requests.get(
        f"http://127.0.0.1:8000/get_orders/{user_id}"
    )

    if res_from_be.status_code == 200:

        main_res = res_from_be.json()

        orders = main_res["orders"]

        if orders:

            for order in orders:

                st.divider()

                st.subheader(order["order_number"])

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.write("Order ID:")
                    st.write(order["id"])

                with col2:

                    st.write("Order Date:")
                    st.write(order["created_at"][:10])

                with col3:

                    st.write("Order Status:")
                    st.write(order["order_status"].upper())

                st.write(
                    f"Total Amount: ₹{order['total_amount']}"
                )

                # VIEW ORDER DETAILS

                if st.button(
                    "View Order Details",
                    key=f"order_{order['id']}"
                ):

                    items_res = requests.get(
                        f"http://127.0.0.1:8000/get_order_items/{order['id']}"
                    )

                    if items_res.status_code == 200:

                        items = items_res.json()["items"]

                        st.write("### Ordered Products")

                        for item in items:

                            st.write(
                                f"{item['product_name']} × {item['quantity']}"
                            )

                            st.write(
                                f"Price: ₹{item['unit_price']}"
                            )

                            st.write(
                                f"Subtotal: ₹{item['subtotal']}"
                            )

                # CANCEL ORDER

                if order["order_status"] in ["pending", "processing"]:

                    if st.button(
                        "Cancel Order",
                        key=f"cancel_{order['id']}"
                    ):

                        payload = {
                            "order_id": order["id"],
                            "user_id": user_id
                        }

                        res_from_be = requests.post(
                            "http://127.0.0.1:8000/cancel_order",
                            json=payload
                        )

                        main_res = res_from_be.json()

                        if main_res["message"] == "Order cancelled successfully":

                            st.success(main_res["message"])

                            st.rerun()

                        else:

                            st.error(main_res["message"])

                elif order["order_status"] == "cancelled":

                    st.info("This order has already been cancelled.")

                else:

                    st.info("This order cannot be cancelled.")

        else:

            st.info("You haven't placed any orders yet.")

    else:

        st.error("Unable to fetch orders")
# ---------------- RETURNS AND EXCHANGES ----------------

elif menu == "Returns & Exchanges":

    st.title("Returns & Exchanges")


# ---------------- SUPPORT TICKETS ----------------

elif menu == "Support Tickets":

    st.title("Customer Support Tickets")

    tab1, tab2 = st.tabs(["Raise a Ticket", "My Tickets"])

    # RAISE TICKET

    with tab1:

        st.subheader("Raise a New Ticket")

        with st.form("TicketForm"):

            subject = st.text_input("Subject")

            category = st.selectbox(
                "Category",
                ["Order", "Payment", "Delivery", "Product", "Other"]
            )

            order_id = st.text_input(
                "Order ID (Optional)"
            )

            description = st.text_area(
                "Describe your issue"
            )

            priority = st.selectbox(
                "Priority",
                ["low", "medium", "high"]
            )

            submit_ticket = st.form_submit_button("Submit Ticket")

            if submit_ticket:

                if subject and description:

                    payload = {
                        "user_id": user_id,
                        "order_id": order_id if order_id else None,
                        "subject": subject,
                        "category": category,
                        "description": description,
                        "priority": priority
                    }

                    res_from_be = requests.post(
                        "http://127.0.0.1:8000/create_ticket",
                        json=payload
                    )

                    main_res = res_from_be.json()

                    if main_res["message"] == "Ticket created successfully":

                        st.success("Ticket created successfully!")

                        st.write(
                            "Your Ticket Number:",
                            main_res["ticket_number"]
                        )

                    else:

                        st.error(main_res["message"])

                else:

                    st.warning("Please enter subject and description.")

    # MY TICKETS

    with tab2:

        st.subheader("My Support Tickets")

        res_from_be = requests.get(
            f"http://127.0.0.1:8000/get_tickets/{user_id}"
        )

        if res_from_be.status_code == 200:

            tickets = res_from_be.json()["tickets"]

            if tickets:

                for ticket in tickets:

                    st.divider()

                    st.subheader(ticket["ticket_number"])

                    st.write("Subject:", ticket["subject"])
                    st.write("Category:", ticket["category"])
                    st.write("Priority:", ticket["priority"].upper())
                    st.write("Status:", ticket["ticket_status"].upper())
                    st.write("Description:", ticket["description"])

                    if st.button(
                        "View Conversation",
                        key=f"ticket_{ticket['id']}"
                    ):

                        messages_res = requests.get(
                            f"http://127.0.0.1:8000/get_ticket_messages/{ticket['id']}"
                        )

                        if messages_res.status_code == 200:

                            messages = messages_res.json()["messages"]

                            st.write("### Conversation")

                            if messages:

                                for message in messages:

                                    if message["sender_id"] == user_id:
                                        st.write("**You:**")
                                    else:
                                        st.write("**Support Team:**")

                                    st.write(message["message"])

                            else:

                                st.info("No messages yet.")

                            reply = st.text_input(
                                "Write a reply",
                                key=f"reply_{ticket['id']}"
                            )

                            if st.button(
                                "Send Reply",
                                key=f"send_{ticket['id']}"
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

                                    if reply_res.json()["message"] == "Message sent successfully":

                                        st.success("Reply sent successfully!")

                                        st.rerun()

                                    else:

                                        st.error("Unable to send reply")

            else:

                st.info("You haven't raised any support tickets yet.")

        else:

            st.error("Unable to fetch support tickets")


# ---------------- AI CHATBOT ----------------

elif menu == "AI Support Chatbot":

    import requests

    st.title("AI Customer Support Assistant")

    st.caption(
        "Your personal shopping assistant. Ask me anything about "
        "products, orders, returns and refunds."
    )

    st.divider()

    # Welcome Message
    with st.chat_message("assistant"):

        st.markdown(
            """
            Hello! Welcome to Customer Support.

            I'm your AI assistant. I can help you with:

            - Product information
            - Order tracking
            - Return and exchange policies
            - Refund information
            - Creating support tickets

            How can I help you today?
            """
        )

    st.divider()

    # Chat Input
    query = st.chat_input(
        "Ask me anything about your orders, products or returns..."
    )

    if query:

        # Customer Message
        with st.chat_message("user"):
            st.write(query)

        # AI Response
        with st.chat_message("assistant"):

            with st.spinner("AI is thinking..."):

                response = requests.post(
                    "http://127.0.0.1:8000/chat",
                    json={"query": query})

                st.write("Status Code:", response.status_code)
                st.write("Response:", response.text)

                if response.status_code == 200:
                    result = response.json()
                    st.write(result["response"])


# ---------------- MY PROFILE ----------------

elif menu == "My Profile":

    st.title("My Profile")

    st.subheader("Personal Information")

    with st.form("ProfileForm"):

        full_name = st.text_input(
            "Full Name",
            value=user_data["full_name"]
        )

        email = st.text_input(
            "Email",
            value=user_data["email"],
            disabled=True
        )

        phone = st.text_input(
            "Phone Number",
            value=user_data["phone"] or ""
        )

        role = st.text_input(
            "Role",
            value=user_data["role"].upper(),
            disabled=True
        )

        update_profile = st.form_submit_button("Save Changes")

        if update_profile:

            if full_name and phone:

                payload = {
                    "user_id": user_id,
                    "full_name": full_name,
                    "phone": phone
                }

                res_from_be = requests.post(
                    "http://127.0.0.1:8000/update_profile",
                    json=payload
                )

                main_res = res_from_be.json()

                if main_res["message"] == "Profile updated successfully":

                    st.success(main_res["message"])

                    st.rerun()

                else:

                    st.error(main_res["message"])

            else:

                st.warning("Please fill in all required fields.")
