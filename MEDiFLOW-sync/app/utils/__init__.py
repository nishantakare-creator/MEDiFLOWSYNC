"""
Utility modules for the Patient Referral Management System
"""

from .db_handler import DatabaseHandler, get_db
from .ocr_reader import OCRReader, get_ocr_reader
from .ai_agent import AIAgent, get_ai_agent
from .auth import AuthManager, get_auth_manager
from .notifications import NotificationManager, get_notification_manager

__all__ = [
    'DatabaseHandler',
    'get_db',
    'OCRReader',
    'get_ocr_reader',
    'AIAgent',
    'get_ai_agent',
    'AuthManager',
    'get_auth_manager',
    'NotificationManager',
    'get_notification_manager'
]
