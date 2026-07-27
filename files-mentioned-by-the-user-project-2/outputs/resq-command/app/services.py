from datetime import datetime
from flask import request
from flask_login import current_user
from app import db
from app.models import AuditLog
def audit(action):
    db.session.add(AuditLog(user_id=current_user.id if current_user.is_authenticated else None, action=action[:255], ip_address=request.remote_addr)); db.session.commit()
def incident_code(): return f"INC-{datetime.utcnow():%Y%m%d}-{datetime.utcnow().microsecond % 10000:04d}"
