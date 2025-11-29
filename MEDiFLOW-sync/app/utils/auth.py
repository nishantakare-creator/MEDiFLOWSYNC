"""
Authentication and authorization utilities
"""

import streamlit as st
import hashlib
from typing import Optional, Dict


class AuthManager:
    """Handle user authentication and session management"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash password using SHA-256
        
        Args:
            password: Plain text password
        
        Returns:
            Hashed password
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def initialize_session():
        """Initialize session state variables"""
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        
        if 'user' not in st.session_state:
            st.session_state.user = None
        
        if 'user_id' not in st.session_state:
            st.session_state.user_id = None
        
        if 'role' not in st.session_state:
            st.session_state.role = None
        
        if 'department' not in st.session_state:
            st.session_state.department = None
    
    @staticmethod
    def login(db, username: str, password: str) -> bool:
        """
        Authenticate user and create session
        
        Args:
            db: Database handler instance
            username: Username
            password: Password (will be hashed)
        
        Returns:
            True if authentication successful
        """
        hashed_password = AuthManager.hash_password(password)
        user = db.authenticate_user(username, hashed_password)
        
        if user:
            st.session_state.authenticated = True
            st.session_state.user = user
            st.session_state.user_id = user['user_id']
            st.session_state.role = user['role']
            st.session_state.department = user['department']
            st.session_state.username = user['username']
            st.session_state.full_name = user['full_name']
            return True
        
        return False
    
    @staticmethod
    def logout():
        """Clear session and logout user"""
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.user_id = None
        st.session_state.role = None
        st.session_state.department = None
        st.session_state.username = None
        st.session_state.full_name = None
    
    @staticmethod
    def is_authenticated() -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    @staticmethod
    def get_current_user() -> Optional[Dict]:
        """Get current user information"""
        return st.session_state.get('user')
    
    @staticmethod
    def get_user_role() -> Optional[str]:
        """Get current user's role"""
        return st.session_state.get('role')
    
    @staticmethod
    def require_authentication():
        """Decorator/function to require authentication"""
        if not AuthManager.is_authenticated():
            st.warning("Please log in to access this page")
            st.stop()
    
    @staticmethod
    def require_role(allowed_roles: list):
        """
        Check if user has required role
        
        Args:
            allowed_roles: List of allowed roles
        """
        AuthManager.require_authentication()
        
        current_role = AuthManager.get_user_role()
        if current_role not in allowed_roles:
            st.error("You don't have permission to access this page")
            st.stop()
    
    @staticmethod
    def display_login_page(db):
        """
        Display login page
        
        Args:
            db: Database handler instance
        
        Returns:
            True if login successful
        """
        st.markdown("""
        <style>
        .login-container {
            max-width: 400px;
            margin: auto;
            padding: 2rem;
            background-color: #f0f2f6;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        </style>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("# 🏥")
            st.title("Patient Referral System")
            st.markdown("### Login")
            
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                
                submit = st.form_submit_button("Login", use_container_width=True)
                
                if submit:
                    if not username or not password:
                        st.error("Please enter both username and password")
                    else:
                        if AuthManager.login(db, username, password):
                            st.success(f"Welcome, {st.session_state.full_name}!")
                            st.rerun()
                        else:
                            st.error("Invalid username or password")
            
            st.markdown("---")
            st.info("""
            **Demo Credentials:**
            
            🩺 **Doctor**
            - Username: `doctor1` | Password: `doctor123`
            
            👨‍⚕️ **PG Resident**
            - Username: `resident1` | Password: `resident123`
            
            👩‍⚕️ **Nursing Staff**
            - Username: `nurse1` | Password: `nurse123`
            
            👔 **Department Head**
            - Username: `depthead1` | Password: `head123`
            """)
    
    @staticmethod
    def display_user_info():
        """Display current user info in sidebar"""
        if AuthManager.is_authenticated():
            with st.sidebar:
                st.markdown("---")
                st.markdown("### 👤 User Info")
                st.markdown(f"**Name:** {st.session_state.full_name}")
                st.markdown(f"**Role:** {st.session_state.role}")
                if st.session_state.department:
                    st.markdown(f"**Department:** {st.session_state.department}")
                
                if st.button("🚪 Logout", use_container_width=True):
                    AuthManager.logout()
                    st.rerun()


def get_auth_manager():
    """Get authentication manager instance"""
    return AuthManager()
