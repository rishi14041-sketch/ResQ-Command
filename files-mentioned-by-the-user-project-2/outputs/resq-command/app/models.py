from datetime import datetime
from flask_login import UserMixin
from app import db

class Timestamped:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class Role(db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(60), unique=True, nullable=False); permissions=db.Column(db.Text, default="")
class Department(db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(120), unique=True, nullable=False); contact=db.Column(db.String(120)); status=db.Column(db.String(25), default="Operational")
class User(UserMixin, Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); username=db.Column(db.String(80), unique=True, nullable=False); email=db.Column(db.String(120), unique=True, nullable=False); password_hash=db.Column(db.String(255), nullable=False)
    role_id=db.Column(db.Integer, db.ForeignKey("role.id"), nullable=False); department_id=db.Column(db.Integer, db.ForeignKey("department.id")); active=db.Column(db.Boolean, default=True); failed_attempts=db.Column(db.Integer, default=0); locked_until=db.Column(db.DateTime)
    role=db.relationship("Role"); department=db.relationship("Department")
    def has_permission(self, action): return self.role and (self.role.name == "System Administrator" or action in (self.role.permissions or "").split(","))
class Incident(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); code=db.Column(db.String(24), unique=True, nullable=False); category=db.Column(db.String(80), nullable=False); severity=db.Column(db.String(20), nullable=False); location=db.Column(db.String(180), nullable=False); description=db.Column(db.Text, nullable=False); status=db.Column(db.String(30), default="Open"); victims=db.Column(db.Integer, default=0); assigned_team=db.Column(db.String(120)); reported_by=db.Column(db.String(120)); latitude=db.Column(db.Float); longitude=db.Column(db.Float)
class Resource(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(120), nullable=False); category=db.Column(db.String(80)); stock=db.Column(db.Integer, default=0); allocated=db.Column(db.Integer, default=0); unit=db.Column(db.String(30), default="units"); warehouse=db.Column(db.String(120)); expiry=db.Column(db.Date)
class Team(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(120), nullable=False); kind=db.Column(db.String(80)); members=db.Column(db.Integer, default=0); availability=db.Column(db.String(30), default="Available"); contact=db.Column(db.String(120)); mission=db.Column(db.String(180))
class Shelter(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(120), nullable=False); location=db.Column(db.String(180)); capacity=db.Column(db.Integer, default=0); occupancy=db.Column(db.Integer, default=0); food_status=db.Column(db.String(30), default="Adequate"); medical_support=db.Column(db.String(30), default="Available"); contact=db.Column(db.String(120))
class Victim(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); full_name=db.Column(db.String(120), nullable=False); condition=db.Column(db.String(80)); rescue_status=db.Column(db.String(50), default="Awaiting"); shelter_id=db.Column(db.Integer, db.ForeignKey("shelter.id")); family_contact=db.Column(db.String(120)); case_notes=db.Column(db.Text); shelter=db.relationship("Shelter")
class Vehicle(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); identifier=db.Column(db.String(80), unique=True, nullable=False); type=db.Column(db.String(80)); status=db.Column(db.String(40), default="Available"); fuel_level=db.Column(db.Integer, default=100); current_location=db.Column(db.String(180)); assignment=db.Column(db.String(180))
class Hospital(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(120), nullable=False); location=db.Column(db.String(180)); capacity=db.Column(db.Integer, default=0); occupied=db.Column(db.Integer, default=0); emergency_contact=db.Column(db.String(120)); status=db.Column(db.String(40), default="Operational")
class Notice(Timestamped, db.Model):
    id=db.Column(db.Integer, primary_key=True); title=db.Column(db.String(180), nullable=False); body=db.Column(db.Text, nullable=False); level=db.Column(db.String(25), default="Information"); audience=db.Column(db.String(100), default="All Departments")
class AuditLog(db.Model):
    id=db.Column(db.Integer, primary_key=True); user_id=db.Column(db.Integer); action=db.Column(db.String(255)); ip_address=db.Column(db.String(64)); created_at=db.Column(db.DateTime, default=datetime.utcnow)
class LoginHistory(db.Model):
    id=db.Column(db.Integer, primary_key=True); user_id=db.Column(db.Integer); success=db.Column(db.Boolean); ip_address=db.Column(db.String(64)); created_at=db.Column(db.DateTime, default=datetime.utcnow)
