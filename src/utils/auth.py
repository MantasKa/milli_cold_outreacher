"""Authentication utilities for the AI Outreach Engine."""

import streamlit as st
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import hashlib
import secrets
from loguru import logger

from ..data.database import get_db
from ..data.models import User
from ..utils.helpers import hash_password, generate_secure_token
from ..utils.validators import EmailValidator
from ..utils.email_service import email_service


class AuthManager:
    """Authentication manager for user sessions."""
    
    def __init__(self):
        self.session_timeout = timedelta(hours=24)
    
    def create_user(self, email: str, password: str, full_name: str = None, 
                   company: str = None) -> Optional[User]:
        """Create a new user account."""
        try:
            # Validate email
            if not EmailValidator.validate_format(email):
                logger.warning(f"Invalid email format: {email}")
                return None
            
            # Check if user already exists
            with next(get_db()) as db:
                existing_user = db.query(User).filter(User.email == email).first()
                if existing_user:
                    logger.warning(f"User already exists: {email}")
                    return None
                
                # Create new user
                hashed_pw = hash_password(password)
                user = User(
                    email=email,
                    hashed_password=hashed_pw,
                    full_name=full_name,
                    company=company
                )
                
                db.add(user)
                db.commit()
                db.refresh(user)
                
                logger.info(f"User created successfully: {email}")
                
                # Send welcome email
                try:
                    email_service.send_welcome_email(email, full_name)
                except Exception as e:
                    logger.warning(f"Failed to send welcome email: {e}")
                
                return user
                
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        try:
            with next(get_db()) as db:
                user = db.query(User).filter(User.email == email).first()
                
                if not user or not user.is_active:
                    logger.warning(f"Authentication failed for user: {email}")
                    return None
                
                # Verify password
                if user.hashed_password == hash_password(password):
                    logger.info(f"User authenticated successfully: {email}")
                    return user
                else:
                    logger.warning(f"Invalid password for user: {email}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        try:
            with next(get_db()) as db:
                return db.query(User).filter(User.id == user_id).first()
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    def update_user(self, user_id: int, **kwargs) -> bool:
        """Update user information."""
        try:
            with next(get_db()) as db:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    return False
                
                for key, value in kwargs.items():
                    if hasattr(user, key):
                        setattr(user, key, value)
                
                user.updated_at = datetime.utcnow()
                db.commit()
                
                logger.info(f"User updated successfully: {user.email}")
                return True
                
        except Exception as e:
            logger.error(f"Error updating user: {e}")
            return False
    
    def deactivate_user(self, user_id: int) -> bool:
        """Deactivate user account."""
        try:
            with next(get_db()) as db:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    return False
                
                user.is_active = False
                user.updated_at = datetime.utcnow()
                db.commit()
                
                logger.info(f"User deactivated: {user.email}")
                return True
                
        except Exception as e:
            logger.error(f"Error deactivating user: {e}")
            return False
    
    def generate_password_reset_token(self, email: str) -> Optional[str]:
        """Generate a password reset token for a user."""
        try:
            with next(get_db()) as db:
                user = db.query(User).filter(User.email == email).first()
                if not user or not user.is_active:
                    logger.warning(f"Password reset requested for non-existent user: {email}")
                    return None
                
                # Generate a secure token
                reset_token = generate_secure_token(32)
                
                # Store token in user's additional data (you might want to create a separate table for this)
                # For now, we'll use a simple approach with session state
                st.session_state[f"reset_token_{email}"] = {
                    'token': reset_token,
                    'expires_at': datetime.utcnow() + timedelta(hours=1)  # Token expires in 1 hour
                }
                
                logger.info(f"Password reset token generated for: {email}")
                
                # Send password reset email
                try:
                    email_service.send_password_reset_email(email, reset_token, user.full_name)
                except Exception as e:
                    logger.warning(f"Failed to send password reset email: {e}")
                
                return reset_token
                
        except Exception as e:
            logger.error(f"Error generating password reset token: {e}")
            return None
    
    def reset_password(self, email: str, token: str, new_password: str) -> bool:
        """Reset user password with token verification."""
        try:
            # Verify token
            token_data = st.session_state.get(f"reset_token_{email}")
            if not token_data or token_data['token'] != token:
                logger.warning(f"Invalid reset token for: {email}")
                return False
            
            if datetime.utcnow() > token_data['expires_at']:
                logger.warning(f"Expired reset token for: {email}")
                # Clean up expired token
                if f"reset_token_{email}" in st.session_state:
                    del st.session_state[f"reset_token_{email}"]
                return False
            
            # Update password
            with next(get_db()) as db:
                user = db.query(User).filter(User.email == email).first()
                if not user:
                    return False
                
                user.hashed_password = hash_password(new_password)
                user.updated_at = datetime.utcnow()
                db.commit()
                
                # Clean up token
                if f"reset_token_{email}" in st.session_state:
                    del st.session_state[f"reset_token_{email}"]
                
                logger.info(f"Password reset successfully for: {email}")
                return True
                
        except Exception as e:
            logger.error(f"Error resetting password: {e}")
            return False
    
    def change_password(self, user_id: int, current_password: str, new_password: str) -> bool:
        """Change user password (requires current password)."""
        try:
            with next(get_db()) as db:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    return False
                
                # Verify current password
                if user.hashed_password != hash_password(current_password):
                    logger.warning(f"Invalid current password for user: {user.email}")
                    return False
                
                # Update password
                user.hashed_password = hash_password(new_password)
                user.updated_at = datetime.utcnow()
                db.commit()
                
                logger.info(f"Password changed successfully for: {user.email}")
                return True
                
        except Exception as e:
            logger.error(f"Error changing password: {e}")
            return False


class SessionManager:
    """Session management for Streamlit."""
    
    def __init__(self):
        self.auth_manager = AuthManager()
    
    def login(self, email: str, password: str) -> bool:
        """Login user and create session."""
        user = self.auth_manager.authenticate_user(email, password)
        
        if user:
            # Store user info in session state
            st.session_state.user_id = user.id
            st.session_state.user_email = user.email
            st.session_state.user_name = user.full_name
            st.session_state.user_company = user.company
            st.session_state.login_time = datetime.utcnow()
            st.session_state.authenticated = True
            
            logger.info(f"User logged in: {email}")
            return True
        
        return False
    
    def logout(self) -> None:
        """Logout user and clear session."""
        if 'user_email' in st.session_state:
            logger.info(f"User logged out: {st.session_state.user_email}")
        
        # Clear session state
        for key in list(st.session_state.keys()):
            del st.session_state[key]
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated."""
        return st.session_state.get('authenticated', False)
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current user information from session."""
        if not self.is_authenticated():
            return None
        
        return {
            'id': st.session_state.get('user_id'),
            'email': st.session_state.get('user_email'),
            'name': st.session_state.get('user_name'),
            'company': st.session_state.get('user_company'),
            'login_time': st.session_state.get('login_time')
        }
    
    def get_user_id(self) -> Optional[int]:
        """Get current user ID."""
        return st.session_state.get('user_id')
    
    def is_session_valid(self) -> bool:
        """Check if current session is still valid."""
        if not self.is_authenticated():
            return False
        
        login_time = st.session_state.get('login_time')
        if not login_time:
            return False
        
        # Check if session has expired
        session_timeout = timedelta(hours=24)
        if datetime.utcnow() - login_time > session_timeout:
            self.logout()
            return False
        
        return True
    
    def require_auth(self, redirect_to: str = "login") -> bool:
        """Require authentication for protected pages."""
        if not self.is_authenticated() or not self.is_session_valid():
            st.warning("Please log in to access this page.")
            st.stop()
            return False
        
        return True


# Global session manager instance
session_manager = SessionManager()


def login_required(func):
    """Decorator to require authentication for functions."""
    def wrapper(*args, **kwargs):
        if not session_manager.require_auth():
            return None
        return func(*args, **kwargs)
    return wrapper


def get_current_user() -> Optional[Dict[str, Any]]:
    """Get current user information."""
    return session_manager.get_current_user()


def get_user_id() -> Optional[int]:
    """Get current user ID."""
    return session_manager.get_user_id()


def is_authenticated() -> bool:
    """Check if user is authenticated."""
    return session_manager.is_authenticated()
