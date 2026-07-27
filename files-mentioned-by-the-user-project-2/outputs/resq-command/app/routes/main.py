from flask import Blueprint, render_template
from flask_login import login_required
from app.models import Incident, Resource, Team, Shelter, Victim, Vehicle, Hospital, Notice
main=Blueprint("main", __name__)
@main.route("/")
def index(): return render_template("landing.html", incidents=Incident.query.order_by(Incident.created_at.desc()).limit(3).all())
@main.route("/dashboard")
@login_required
def dashboard():
    stats={"Active Emergencies":Incident.query.filter(Incident.status!="Closed").count(),"Critical Incidents":Incident.query.filter_by(severity="Critical").count(),"Teams Deployed":Team.query.filter_by(availability="Deployed").count(),"Victims Rescued":Victim.query.filter_by(rescue_status="Rescued").count(),"Available Shelters":Shelter.query.filter(Shelter.occupancy < Shelter.capacity).count(),"Medical Units":Hospital.query.filter_by(status="Operational").count(),"Vehicles Ready":Vehicle.query.filter_by(status="Available").count(),"Resources Remaining":sum((r.stock-r.allocated) for r in Resource.query.all())}
    return render_template("dashboard.html",stats=stats,incidents=Incident.query.order_by(Incident.created_at.desc()).limit(6).all(),notices=Notice.query.order_by(Notice.created_at.desc()).limit(4).all())
