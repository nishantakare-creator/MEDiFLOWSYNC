"""
Workflow visualization components for Streamlit
Color-coded status badges and timeline views with arrow flow
"""

import streamlit as st


def render_enhanced_workflow_timeline(referral: dict, timeline_events: list = None):
    """
    Render visual arrow-flow timeline: Referring Dept → Referred Dept → Follow-Up → Closed
    With color-coded status indicators (Gray→Blue→Green/Yellow/Red→Purple→Black)
    """
    
    # Status color mapping (NEW COLORS)
    status_colors = {
        'Created': '#808080',      # Gray
        'Sent': '#007bff',         # Blue
        'Accepted': '#00c851',     # Green
        'Awaiting': '#ffbb33',     # Yellow
        'In Progress': '#ffbb33',  # Yellow
        'Actioned': '#007bff',     # Blue
        'Follow-Up': '#9933ff',    # Purple
        'Declined': '#ff4444',     # Red
        'Rejected': '#ff4444',     # Red
        'Closed': '#000000'        # Black
    }
    
    current_status = referral['status']
    referral_type = referral.get('referral_type', 'Complete Transfer')
    source_dept = referral.get('source_department', 'Unknown')
    target_dept = referral.get('target_department', referral['department'])
    
    # Build workflow stages
    stages = [
        {'name': f'Referring Dept<br/><small>{source_dept}</small>', 'status': 'Created', 'icon': '🏥'},
        {'name': f'Referred Dept<br/><small>{target_dept}</small>', 'status': 'Sent', 'icon': '📤'},
        {'name': 'Accepted/<br/>Await/Declined', 'status': current_status, 'icon': '📋'},
        {'name': 'Follow-Up<br/>24-48hr', 'status': 'Follow-Up', 'icon': '🔔'},
        {'name': 'Closed', 'status': 'Closed', 'icon': '✅'}
    ]
    
    # Determine active stages
    stage_statuses = []
    if current_status == 'Created':
        stage_statuses = [True, False, False, False, False]
    elif current_status in ['Sent', 'Accepted']:
        stage_statuses = [True, True, True, False, False]
    elif current_status in ['In Progress', 'Awaiting', 'Actioned']:
        stage_statuses = [True, True, True, False, False]
    elif current_status == 'Follow-Up':
        stage_statuses = [True, True, True, True, False]
    elif current_status == 'Closed':
        stage_statuses = [True, True, True, True, True]
    elif current_status in ['Declined', 'Rejected']:
        stage_statuses = [True, True, True, False, False]
    else:
        stage_statuses = [True, False, False, False, False]
    
    # Build HTML
    html = """
    <div style='background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 10px 0;'>
        <div style='display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap;'>
    """
    
    for i, (stage, is_active) in enumerate(zip(stages, stage_statuses)):
        # Determine color
        if is_active:
            if stage['status'] in status_colors:
                bg_color = status_colors[stage['status']]
            elif current_status in status_colors:
                bg_color = status_colors[current_status]
            else:
                bg_color = '#007bff'
            text_color = 'white'
            opacity = '1'
        else:
            bg_color = '#e9ecef'
            text_color = '#6c757d'
            opacity = '0.5'
        
        # Stage box
        html += f"""
        <div style='flex: 1; min-width: 120px; text-align: center; opacity: {opacity};'>
            <div style='
                background: {bg_color};
                color: {text_color};
                padding: 15px 10px;
                border-radius: 8px;
                margin: 5px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                font-weight: bold;
            '>
                <div style='font-size: 24px; margin-bottom: 5px;'>{stage['icon']}</div>
                <div style='font-size: 12px; line-height: 1.3;'>{stage['name']}</div>
            </div>
        </div>
        """
        
        # Add arrow between stages (except last)
        if i < len(stages) - 1:
            arrow_color = '#007bff' if stage_statuses[i+1] else '#dee2e6'
            html += f"""
            <div style='color: {arrow_color}; font-size: 30px; font-weight: bold; padding: 0 5px;'>
                →
            </div>
            """
    
    html += """
        </div>
    </div>
    """
    
    st.markdown(html, unsafe_allow_html=True)
    
    # Status legend
    st.markdown("**Status Colors:** <span style='background:#808080;color:white;padding:2px 8px;border-radius:5px;'>Gray=Created</span> "
                "<span style='background:#007bff;color:white;padding:2px 8px;border-radius:5px;'>Blue=Sent</span> "
                "<span style='background:#00c851;color:white;padding:2px 8px;border-radius:5px;'>Green=Accepted</span> "
                "<span style='background:#ffbb33;color:black;padding:2px 8px;border-radius:5px;'>Yellow=In Progress</span> "
                "<span style='background:#ff4444;color:white;padding:2px 8px;border-radius:5px;'>Red=Declined</span> "
                "<span style='background:#9933ff;color:white;padding:2px 8px;border-radius:5px;'>Purple=Follow-Up</span> "
                "<span style='background:#000000;color:white;padding:2px 8px;border-radius:5px;'>Black=Closed</span>",
                unsafe_allow_html=True)


def render_status_badge(status: str, show_label: bool = True) -> str:
    """Render a color-coded status badge"""
    
    color_map = {
        'Created': '#808080',
        'Sent': '#808080',
        'Accepted': '#00c851',
        'Awaiting': '#ffbb33',
        'Seen': '#ffbb33',
        'In Progress': '#ffbb33',
        'Actioned': '#007bff',
        'Follow-Up': '#007bff',
        'Declined': '#ff4444',
        'Rejected': '#ff4444',
        'Closed': '#000000'
    }
    
    color = color_map.get(status, '#808080')
    label = status if show_label else ""
    
    badge_html = f"""
    <span style='
        background: {color};
        color: white;
        padding: 6px 14px;
        border-radius: 16px;
        font-weight: bold;
        font-size: 0.85em;
        display: inline-block;
        margin: 2px;
    '>{label}</span>
    """
    
    return badge_html


def render_workflow_stages(current_status: str, has_followup: bool = False):
    """Render full workflow stage tracker"""
    
    stages = [
        ('Created', '📝'),
        ('Sent', '📤'),
        ('Accepted', '✅'),
        ('Awaiting', '⏳'),
        ('In Progress', '🔄'),
        ('Actioned', '🎯'),
        ('Follow-Up', '🔔'),
        ('Closed', '✔️')
    ]
    
    # Build HTML
    stages_html = "<div style='display: flex; gap: 8px; flex-wrap: wrap; align-items: center; padding: 10px 0;'>"
    
    for stage, icon in stages:
        is_active = False
        
        # Determine if stage is active
        if stage == current_status:
            is_active = True
        elif stage == 'Follow-Up' and has_followup:
            is_active = True
        elif stage == 'Awaiting' and current_status == 'In Progress':
            is_active = True
        elif stage == 'Sent' and current_status in ['Created', 'Accepted']:
            is_active = True
        
        # Render badge
        if is_active:
            stages_html += render_status_badge(stage, show_label=True)
        else:
            # Inactive stage
            stages_html += f"""
            <span style='
                background: #f0f0f0;
                color: #999;
                padding: 6px 14px;
                border-radius: 16px;
                font-size: 0.85em;
                display: inline-block;
                margin: 2px;
            '>{icon} {stage}</span>
            """
    
    stages_html += "</div>"
    
    return stages_html


def render_action_history(actions: list):
    """Render action history timeline"""
    
    if not actions:
        return "<p style='color: #999; font-style: italic;'>No actions recorded yet</p>"
    
    timeline_html = "<div style='border-left: 3px solid #007bff; padding-left: 20px; margin: 20px 0;'>"
    
    for action in actions:
        action_type = action['action_type']
        user_name = action['full_name']
        timestamp = action['timestamp'][:16]
        reason = action.get('reason', '')
        
        # Action icon
        icon_map = {
            'accept': '✅',
            'decline': '❌',
            'seen': '👀'
        }
        icon = icon_map.get(action_type.lower(), '📌')
        
        # Build action card
        timeline_html += f"""
        <div style='
            background: #f8f9fa;
            padding: 12px;
            margin-bottom: 12px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        '>
            <div style='font-weight: bold; color: #333; margin-bottom: 4px;'>
                {icon} {action_type.title()}
            </div>
            <div style='font-size: 0.9em; color: #666;'>
                By: {user_name} | {timestamp}
            </div>
            {f"<div style='font-size: 0.85em; color: #888; margin-top: 4px; font-style: italic;'>Reason: {reason}</div>" if reason else ""}
        </div>
        """
    
    timeline_html += "</div>"
    
    return timeline_html


def render_followup_card(followup: dict, show_actions: bool = True):
    """Render a follow-up card"""
    
    fu_id = followup['id']
    scheduled = followup['scheduled_at'][:16]
    notes = followup.get('notes', 'No notes')
    closed = followup['closed']
    outcome = followup.get('outcome', '')
    
    status_badge = "🟢 Open" if not closed else "✅ Completed"
    bg_color = "#fff3cd" if not closed else "#d4edda"
    
    card_html = f"""
    <div style='
        background: {bg_color};
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
        border-left: 4px solid {"#ffc107" if not closed else "#28a745"};
    '>
        <div style='font-weight: bold; margin-bottom: 8px;'>
            {status_badge} Follow-Up
        </div>
        <div style='font-size: 0.9em; margin-bottom: 4px;'>
            📅 Scheduled: {scheduled}
        </div>
        <div style='font-size: 0.9em; color: #555;'>
            📝 Notes: {notes}
        </div>
        {f"<div style='font-size: 0.9em; color: #555; margin-top: 8px;'>✅ Outcome: {outcome}</div>" if outcome else ""}
    </div>
    """
    
    return card_html


def render_priority_indicator(priority: str) -> str:
    """Render priority indicator badge"""
    
    priority_colors = {
        'Critical': ('#ff4444', '🔴'),
        'High': ('#ff8800', '🟠'),
        'Medium': ('#ffbb33', '🟡'),
        'Low': ('#00c851', '🟢')
    }
    
    color, icon = priority_colors.get(priority, ('#808080', '⚪'))
    
    return f"""
    <span style='
        background: {color};
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.8em;
    '>{icon} {priority}</span>
    """


def render_department_badge(department: str) -> str:
    """Render department badge"""
    
    dept_colors = {
        'Cardiology': '#e74c3c',
        'Neurology': '#9b59b6',
        'Orthopedics': '#3498db',
        'Pediatrics': '#f39c12',
        'Emergency': '#e74c3c',
        'Surgery': '#c0392b',
        'Radiology': '#16a085',
        'Lab': '#27ae60',
        'Pathology': '#2980b9'
    }
    
    color = dept_colors.get(department, '#95a5a6')
    
    return f"""
    <span style='
        background: {color};
        color: white;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.85em;
        font-weight: 600;
    '>{department}</span>
    """


# Usage example in Streamlit
def demo_workflow_components():
    """Demo function showing how to use workflow components"""
    
    st.markdown("## Workflow Component Demo")
    
    # Status badges
    st.markdown("### Status Badges")
    st.markdown(render_status_badge('Created'), unsafe_allow_html=True)
    st.markdown(render_status_badge('Accepted'), unsafe_allow_html=True)
    st.markdown(render_status_badge('In Progress'), unsafe_allow_html=True)
    st.markdown(render_status_badge('Declined'), unsafe_allow_html=True)
    st.markdown(render_status_badge('Closed'), unsafe_allow_html=True)
    
    # Workflow stages
    st.markdown("### Workflow Stage Tracker")
    st.markdown(render_workflow_stages('Accepted', has_followup=True), unsafe_allow_html=True)
    
    # Priority indicators
    st.markdown("### Priority Indicators")
    st.markdown(render_priority_indicator('Critical'), unsafe_allow_html=True)
    st.markdown(render_priority_indicator('High'), unsafe_allow_html=True)
    st.markdown(render_priority_indicator('Medium'), unsafe_allow_html=True)
    st.markdown(render_priority_indicator('Low'), unsafe_allow_html=True)
    
    # Department badges
    st.markdown("### Department Badges")
    st.markdown(render_department_badge('Cardiology'), unsafe_allow_html=True)
    st.markdown(render_department_badge('Neurology'), unsafe_allow_html=True)
    st.markdown(render_department_badge('Emergency'), unsafe_allow_html=True)
