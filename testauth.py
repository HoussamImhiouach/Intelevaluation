import streamlit as st

# Simulate a database of users
USER_DATABASE = {
    "admin": "password123",
    "user1": "mypassword",
}

# Function to verify credentials
def authenticate(username, password):
    return USER_DATABASE.get(username) == password

# Login Page
def login_page():
    st.title("Login Page")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    login_button = st.button("Login")

    if login_button:
        if authenticate(username, password):
            st.session_state['is_authenticated'] = True
            st.session_state['username'] = username
            st.success("Login successful!")
        else:
            st.error("Invalid username or password.")

# Authenticated Page
def authenticated_page():
    if not st.session_state.get('is_authenticated'):
        st.warning("You need to log in first!")
        st.stop()  # Stops further execution and renders the warning
    st.title(f"Welcome, {st.session_state['username']}!")
    st.write("This is the authenticated page.")
    if st.button("Logout"):
        st.session_state['is_authenticated'] = False
        st.experimental_rerun()

# Main Application Logic
if 'is_authenticated' not in st.session_state:
    st.session_state['is_authenticated'] = False

if st.session_state['is_authenticated']:
    authenticated_page()
else:
    login_page()
