from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from datetime import datetime, timedelta
from typing import List

# Import DB helper from utils
from app.utils.db_handler import get_db

app = FastAPI(title="Referral Management API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = get_db()

# Simple in-memory websocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                try:
                    connection.close()
                except Exception:
                    pass

manager = ConnectionManager()


@app.post("/api/referral/{referral_id}/action")
async def referral_action(referral_id: int, action_type: str, user_id: int, reason: str = None):
    """Endpoint to record an action on a referral (Accept, Seen, Decline)"""
    db = DB
    # Validate referral
    ref = db.get_referral_by_id(referral_id)
    if not ref:
        raise HTTPException(status_code=404, detail="Referral not found")

    action_id = db.create_referral_action(referral_id, action_type, user_id, reason)

    # Map actions to status updates
    status_map = {
        'accept': 'Accepted',
        'seen': 'In Progress',
        'decline': 'Rejected'
    }

    status = status_map.get(action_type.lower())
    if status:
        db.update_referral_status(referral_id, status, user_id)

    # Broadcast update
    await manager.broadcast({"type": "referral_action", "referral_id": referral_id, "action_type": action_type, "status": status})

    return JSONResponse({"ok": True, "action_id": action_id})


@app.post("/api/referral/{referral_id}/followup")
async def create_followup(referral_id: int, scheduled_after_hours: int = 24, notes: str = None, created_by: int = None):
    """Schedule a follow-up after specified hours"""
    db = DB
    ref = db.get_referral_by_id(referral_id)
    if not ref:
        raise HTTPException(status_code=404, detail="Referral not found")

    scheduled_at = datetime.utcnow() + timedelta(hours=scheduled_after_hours)
    scheduled_at_str = scheduled_at.isoformat()
    fu_id = db.create_followup(referral_id, scheduled_at_str, created_by or ref['created_by'], notes)

    await manager.broadcast({"type": "followup_scheduled", "referral_id": referral_id, "followup_id": fu_id, "scheduled_at": scheduled_at_str})
    return JSONResponse({"ok": True, "followup_id": fu_id})


@app.post("/api/referral/{referral_id}/upload_report")
async def upload_report(referral_id: int, file: UploadFile = File(...), uploaded_by: int = None, doc_type: str = 'report'):
    db = DB
    ref = db.get_referral_by_id(referral_id)
    if not ref:
        raise HTTPException(status_code=404, detail="Referral not found")

    uploads_dir = os.getenv('UPLOADS_DIR', 'uploads/reports')
    os.makedirs(uploads_dir, exist_ok=True)
    filename = f"ref_{referral_id}_{int(datetime.utcnow().timestamp())}_{file.filename}"
    file_path = os.path.join(uploads_dir, filename)

    with open(file_path, 'wb') as out_file:
        content = await file.read()
        out_file.write(content)

    doc_id = db.add_document(referral_id, file_path, uploaded_by or ref['created_by'], doc_type)

    # Update referral status to indicate report submitted
    db.update_referral_status(referral_id, 'Actioned', uploaded_by or ref['created_by'])

    await manager.broadcast({"type": "report_uploaded", "referral_id": referral_id, "doc_id": doc_id, "file_path": file_path})

    return JSONResponse({"ok": True, "doc_id": doc_id, "file_path": file_path})


@app.websocket("/ws/notifications")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # simple echo or ignore
            await websocket.send_text(f"pong: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)

