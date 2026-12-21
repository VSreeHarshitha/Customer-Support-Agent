import streamlit as st
import requests
from frontend.config import API_BASE_URL

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🤖",
    layout="centered"
)

st.title("AI Customer Support Agent")

t1, t2 = st.tabs(["Login", "Register"])


# ---------------- LOGIN ----------------

with t1:

    st.subheader("Login to your Account")

    with st.form("LoginForm"):

        email = st.text_input(
            "Email",
            placeholder="Enter your email"
        )

        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password"
        )

        role = st.selectbox(
            "Select Role",
            ["customer", "admin"]
        )

        login_btn = st.form_submit_button("Login")

        if login_btn:

            if not email or not password:

                st.warning("Please fill all the fields")

            else:

                payload = {
                    "email": email,
                    "password": password,
                    "role": role
                }

                res_from_be = requests.post(
                    f"{API_BASE_URL}/login",
                    json=payload
                )

                if res_from_be.status_code == 200:

                    main_res = res_from_be.json()

                    if main_res["message"] == "Login successful":
                        st.success("Login successful!")
                        user_data = main_res["user"]
                        user_id = str(user_data["id"])

                        if user_data["role"] == "customer":
                            st.markdown(f'<a href="/customer_dashboard?user_id={user_id}">Go to Customer Dashboard</a>',unsafe_allow_html=True)

                        elif user_data["role"] == "admin":
                            st.markdown(f'<a href="/admin_dashboard?user_id={user_id}">Go to Admin Dashboard</a>',unsafe_allow_html=True)

                    else:
                        st.error(main_res["message"])


# ---------------- REGISTER ----------------

with t2:

    st.subheader("Create a New Account")

    with st.form("RegisterForm"):

        name = st.text_input(
            "Name",
            placeholder="Enter your name"
        )

        email = st.text_input(
            "Email",
            placeholder="Enter your email"
        )

        password = st.text_input(
            "Password",
            placeholder="Enter password",
            type="password"
        )

        c_password = st.text_input(
            "Confirm Password",
            placeholder="Re-enter password",
            type="password"
        )

        phone = st.text_input(
            "Phone",
            placeholder="Enter phone number"
        )

        role = st.selectbox(
            "Select Role",
            ["customer", "admin"]
        )

        reg_btn = st.form_submit_button("Register")

        if reg_btn:

            if not name or not email or not password or not phone:

                st.warning("Please fill all the fields")

            elif password != c_password:

                st.error("Passwords do not match")

            else:

                payload = {
                    "full_name": name,
                    "email": email,
                    "password": password,
                    "phone": phone,
                    "role": role
                }

                res_from_be = requests.post(
                    f"{API_BASE_URL}/registration",
                    json=payload
                )

                if res_from_be.status_code == 200:

                    main_res = res_from_be.json()

                    if main_res["message"] == "Successfully registered":

                        st.success(main_res["message"])

                    else:

                        st.error(main_res["message"])

                else:

                    st.error("Registration failed")
