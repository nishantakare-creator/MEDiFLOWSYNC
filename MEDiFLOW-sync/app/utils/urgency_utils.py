"""
Urgency Level Utilities
Handles 5-level triage priority system configuration and calculations
"""

from datetime import datetime, timedelta
from typing import Dict, Tuple


# 5-Level Urgency Configuration
URGENCY_LEVELS = {
    'Level 1': {
        'name': 'Immediate',
        'description': 'Life-Threatening; needs Immediate Life-Saving Intervention',
        'response_time_minutes': 0,
        'follow_up_minutes': 30,
        'color': '#ff0000',  # Red
        'icon': '🚨',
        'priority_order': 1,
        'auto_escalate': True,
        'bypass_acceptance': True
    },
    'Level 2': {
        'name': 'Emergency',
        'description': 'Potentially Life-Threatening',
        'response_time_minutes': 15,
        'follow_up_minutes': 60,
        'color': '#ff8800',  # Orange
        'icon': '⚠️',
        'priority_order': 2,
        'auto_escalate': True,
        'bypass_acceptance': False
    },
    'Level 3': {
        'name': 'Urgent',
        'description': 'Serious but not life-threatening',
        'response_time_minutes': 60,
        'follow_up_minutes': 360,
        'color': '#ffbb33',  # Yellow
        'icon': '⏰',
        'priority_order': 3,
        'auto_escalate': False,
        'bypass_acceptance': False
    },
    'Level 4': {
        'name': 'Semi-Urgent',
        'description': 'Needs care but not life-threatening',
        'response_time_minutes': 120,
        'follow_up_minutes': 720,
        'color': '#007bff',  # Blue
        'icon': '📋',
        'priority_order': 4,
        'auto_escalate': False,
        'bypass_acceptance': False
    },
    'Level 5': {
        'name': 'Non-Urgent',
        'description': 'Needs treatment but can be delayed; often minor',
        'response_time_minutes': 240,
        'follow_up_minutes': 1440,
        'color': '#00c851',  # Green
        'icon': '✅',
        'priority_order': 5,
        'auto_escalate': False,
        'bypass_acceptance': False
    }
}


def get_urgency_config(urgency_level: str) -> Dict:
    """Get configuration for an urgency level"""
    return URGENCY_LEVELS.get(urgency_level, URGENCY_LEVELS['Level 5'])


def calculate_urgency_deadline(urgency_level: str, created_at: datetime = None) -> datetime:
    """Calculate deadline based on urgency level and creation time"""
    if created_at is None:
        created_at = datetime.now()
    
    config = get_urgency_config(urgency_level)
    response_time = config['response_time_minutes']
    
    return created_at + timedelta(minutes=response_time)


def calculate_follow_up_time(urgency_level: str, created_at: datetime = None) -> datetime:
    """Calculate follow-up time based on urgency level"""
    if created_at is None:
        created_at = datetime.now()
    
    config = get_urgency_config(urgency_level)
    follow_up_time = config['follow_up_minutes']
    
    return created_at + timedelta(minutes=follow_up_time)


def is_deadline_breached(deadline: datetime) -> bool:
    """Check if urgency deadline has been breached"""
    if deadline is None:
        return False
    
    return datetime.now() > deadline


def get_time_remaining(deadline: datetime) -> Tuple[bool, str]:
    """
    Get time remaining until deadline
    Returns: (is_overdue, time_string)
    """
    if deadline is None:
        return False, "No deadline"
    
    now = datetime.now()
    delta = deadline - now
    
    if delta.total_seconds() < 0:
        # Overdue
        delta = now - deadline
        total_minutes = int(delta.total_seconds() / 60)
        
        if total_minutes < 60:
            return True, f"Overdue by {total_minutes} min"
        else:
            hours = total_minutes // 60
            minutes = total_minutes % 60
            return True, f"Overdue by {hours}h {minutes}m"
    else:
        # Time remaining
        total_minutes = int(delta.total_seconds() / 60)
        
        if total_minutes < 60:
            return False, f"{total_minutes} min remaining"
        else:
            hours = total_minutes // 60
            minutes = total_minutes % 60
            return False, f"{hours}h {minutes}m remaining"


def get_urgency_badge_html(urgency_level: str, show_time: bool = False, deadline: datetime = None) -> str:
    """Generate HTML badge for urgency level display"""
    config = get_urgency_config(urgency_level)
    
    badge_html = f"""
    <span style='
        background: {config['color']};
        color: white;
        padding: 5px 12px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.9em;
        display: inline-block;
        margin: 2px;
    '>
        {config['icon']} {config['name']}
    </span>
    """
    
    if show_time and deadline:
        is_overdue, time_str = get_time_remaining(deadline)
        time_color = '#ff0000' if is_overdue else '#00c851'
        badge_html += f"""
        <span style='
            background: {time_color};
            color: white;
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 0.85em;
            margin-left: 5px;
        '>
            {time_str}
        </span>
        """
    
    return badge_html


def sort_referrals_by_urgency(referrals: list) -> list:
    """
    Sort referrals by urgency level first, then by created_at
    Highest urgency (Level 1) appears first
    """
    def urgency_sort_key(ref):
        urgency = ref.get('urgency_level', 'Level 5')
        config = get_urgency_config(urgency)
        priority_order = config['priority_order']
        created_at = ref.get('created_at', '')
        
        # Sort by priority order (ascending) and created_at (descending)
        return (priority_order, created_at)
    
    return sorted(referrals, key=urgency_sort_key)


def should_flash_alert(urgency_level: str) -> bool:
    """Determine if referral should have flashing red alert"""
    config = get_urgency_config(urgency_level)
    return urgency_level in ['Level 1', 'Level 2']


def get_urgency_notification_message(urgency_level: str, referral_code: str, patient_name: str) -> str:
    """Generate notification message based on urgency level"""
    config = get_urgency_config(urgency_level)
    
    if urgency_level == 'Level 1':
        return f"🚨 IMMEDIATE - LIFE THREATENING: {referral_code} | Patient: {patient_name} | REQUIRES IMMEDIATE ACTION!"
    elif urgency_level == 'Level 2':
        return f"⚠️ EMERGENCY: {referral_code} | Patient: {patient_name} | Response needed within 15 minutes"
    elif urgency_level == 'Level 3':
        return f"⏰ URGENT: {referral_code} | Patient: {patient_name} | Response needed within 1 hour"
    else:
        return f"📋 New Referral: {referral_code} | Patient: {patient_name}"


def get_urgency_select_options() -> list:
    """Get formatted options for urgency level dropdown"""
    options = []
    for level_key, config in URGENCY_LEVELS.items():
        response_time = config['response_time_minutes']
        if response_time == 0:
            time_str = "[0 min]"
        elif response_time < 60:
            time_str = f"[{response_time} min]"
        else:
            hours = response_time // 60
            time_str = f"[{hours} hr{'s' if hours > 1 else ''}]"
        
        label = f"{level_key} — {config['name']} ({config['description']}) {time_str}"
        options.append((level_key, label))
    
    return options
