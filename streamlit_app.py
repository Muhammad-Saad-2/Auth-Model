"""
Complete Streamlit frontend application with authentication flow
"""
import streamlit as st
import requests
import json
from typing import Optional


# Configuration
API_BASE_URL = "http://localhost:8000"

# Initialize session state
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "current_view" not in st.session_state:
    st.session_state.current_view = "login"
if "registration_email" not in st.session_state:
    st.session_state.registration_email = None


def make_api_request(endpoint: str, method: str = "GET", data: dict = None, token: str = None):
    """Make API request to FastAPI backend"""
    url = f"{API_BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        if method == "POST":
            if endpoint == "/auth/token":
                # OAuth2 form data for login
                response = requests.post(url, data=data)
            else:
                response = requests.post(url, json=data, headers=headers)
        else:
            response = requests.get(url, headers=headers)
        
        return response
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return None


def register_user(username: str, email: str, password: str):
    """Register a new user"""
    data = {
        "username": username,
        "email": email,
        "password": password
    }
    
    response = make_api_request("/auth/register", "POST", data)
    
    if response and response.status_code == 201:
        st.success("Registration successful! Check your email for the OTP verification code.")
        st.session_state.registration_email = email
        st.session_state.current_view = "verify_otp"
        st.rerun()
    elif response:
        error_detail = response.json().get("detail", "Registration failed")
        st.error(f"Registration failed: {error_detail}")
    else:
        st.error("Unable to connect to the server")


def verify_otp(email: str, otp: str):
    """Verify OTP and get tokens"""
    data = {
        "email": email,
        "otp": otp
    }
    
    response = make_api_request("/auth/verify-otp", "POST", data)
    
    if response and response.status_code == 200:
        token_data = response.json()
        st.session_state.access_token = token_data["access_token"]
        st.success("Email verified successfully! Welcome!")
        load_user_info()
        st.session_state.current_view = "dashboard"
        st.rerun()
    elif response:
        error_detail = response.json().get("detail", "OTP verification failed")
        st.error(f"Verification failed: {error_detail}")
    else:
        st.error("Unable to connect to the server")


def resend_otp(email: str):
    """Resend OTP"""
    data = {"email": email}
    
    response = make_api_request("/auth/resend-otp", "POST", data)
    
    if response and response.status_code == 200:
        st.success("OTP has been resent to your email address.")
    elif response:
        error_detail = response.json().get("detail", "Failed to resend OTP")
        st.error(f"Error: {error_detail}")
    else:
        st.error("Unable to connect to the server")


def login_user(email: str, password: str):
    """Login user with email and password"""
    data = {
        "username": email,  # FastAPI OAuth2 uses 'username' field for email
        "password": password
    }
    
    response = make_api_request("/auth/token", "POST", data)
    
    if response and response.status_code == 200:
        token_data = response.json()
        st.session_state.access_token = token_data["access_token"]
        st.success("Login successful!")
        load_user_info()
        st.session_state.current_view = "dashboard"
        st.rerun()
    elif response:
        error_detail = response.json().get("detail", "Login failed")
        st.error(f"Login failed: {error_detail}")
    else:
        st.error("Unable to connect to the server")


def load_user_info():
    """Load current user information"""
    response = make_api_request("/users/me", "GET", token=st.session_state.access_token)
    
    if response and response.status_code == 200:
        st.session_state.user_info = response.json()
    else:
        st.session_state.access_token = None
        st.session_state.user_info = None


def logout():
    """Logout user"""
    st.session_state.access_token = None
    st.session_state.user_info = None
    st.session_state.current_view = "login"
    st.success("Logged out successfully!")
    st.rerun()


def show_login_page():
    """Display login/register page"""
    st.title("🔐 FastAPI Authentication System")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login to your account")
        
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if email and password:
                    login_user(email, password)
                else:
                    st.error("Please fill in all fields")
    
    with tab2:
        st.subheader("Create a new account")
        
        with st.form("register_form"):
            username = st.text_input("Username", placeholder="Choose a username")
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Create a password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            submit_button = st.form_submit_button("Register")
            
            if submit_button:
                if username and email and password and confirm_password:
                    if password != confirm_password:
                        st.error("Passwords do not match")
                    else:
                        register_user(username, email, password)
                else:
                    st.error("Please fill in all fields")


def show_otp_verification_page():
    """Display OTP verification page"""
    st.title("📧 Email Verification")
    st.write(f"We've sent a verification code to **{st.session_state.registration_email}**")
    
    with st.form("otp_form"):
        otp = st.text_input("Enter OTP", placeholder="Enter the 6-digit code", max_chars=6)
        submit_button = st.form_submit_button("Verify")
        
        if submit_button:
            if otp and len(otp) == 6 and otp.isdigit():
                verify_otp(st.session_state.registration_email, otp)
            else:
                st.error("Please enter a valid 6-digit OTP")
    
    st.write("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Resend OTP"):
            resend_otp(st.session_state.registration_email)
    
    with col2:
        if st.button("← Back to Login"):
            st.session_state.current_view = "login"
            st.rerun()


def show_dashboard():
    """Display protected dashboard"""
    if not st.session_state.access_token or not st.session_state.user_info:
        st.session_state.current_view = "login"
        st.rerun()
        return
    
    # Header with user info and logout
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title(f"Welcome, {st.session_state.user_info['username']}! 👋")
    
    with col2:
        if st.button("Logout"):
            logout()
    
    st.write("---")
    
    # User information display
    st.subheader("📊 Your Account Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("User ID", st.session_state.user_info['id'])
        st.metric("Username", st.session_state.user_info['username'])
    
    with col2:
        st.metric("Email", st.session_state.user_info['email'])
        verification_status = "✅ Verified" if st.session_state.user_info['is_verified'] else "❌ Not Verified"
        st.metric("Email Status", verification_status)
    
    st.write("---")
    
    # Dashboard content
    st.subheader("🎯 Dashboard")
    st.info("This is your protected dashboard. You can only access this page with a valid authentication token.")
    
    # Additional dashboard features could be added here
    st.write("### Features coming soon:")
    st.write("- Profile management")
    st.write("- Password change")
    st.write("- Account settings")
    st.write("- Activity logs")


def main():
    """Main application function"""
    st.set_page_config(
        page_title="FastAPI Auth System",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Load user info if token exists
    if st.session_state.access_token and not st.session_state.user_info:
        load_user_info()
    
    # Route to appropriate page
    if st.session_state.current_view == "login":
        show_login_page()
    elif st.session_state.current_view == "verify_otp":
        show_otp_verification_page()
    elif st.session_state.current_view == "dashboard":
        show_dashboard()


if __name__ == "__main__":
    main()