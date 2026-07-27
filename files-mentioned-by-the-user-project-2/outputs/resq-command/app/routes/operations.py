from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, send_file
from flask_login import login_required, current_user
from sqlalchemy import or_
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from io import BytesIO
from app import db
from app.models import Incident, Resource, Team, Shelter, Victim, Vehicle, Hospital, Notice
from app.services import audit, incident_code
operations=Blueprint("operations", __name__)
ENTITIES={"incidents":(Incident,"Incident"),"resources":(Resource,"Resource"),"teams":(Team,"Rescue Team"),"shelters":(Shelter,"Shelter"),"victims":(Victim,"Victim"),"vehicles":(Vehicle,"Vehicle"),"hospitals":(Hospital,"Hospital"),"notices":(Notice,"Notice")}
FIELDS={"incidents":["category","severity","location","description","status","victims","assigned_team","reported_by","latitude","longitude"],"resources":["name","category","stock","allocated","unit","warehouse"],"teams":["name","kind","members","availability","contact","mission"],"shelters":["name","location","capacity","occupancy","food_status","medical_support","contact"],"victims":["full_name","condition","rescue_status","shelter_id","family_contact","case_notes"],"vehicles":["identifier","type","status","fuel_level","current_location","assignment"],"hospitals":["name","location","capacity","occupied","emergency_contact","status"],"notices":["title","body","level","audience"]}
def allowed(action):
    if not current_user.has_permission(action): abort(403)
def writable():
    if current_user.role.name == "Read Only Observer": abort(403)
def assign(obj, key):
    for f in FIELDS[key]:
        if f in request.form:
            v=request.form[f].strip()
            if f in {"stock","allocated","members","capacity","occupancy","fuel_level","victims","shelter_id"}: v=int(v or 0) if v else None
            if f in {"latitude","longitude"}: v=float(v) if v else None
            setattr(obj,f,v)
@operations.route("/<key>")
@login_required
def list_entity(key):
    allowed(key)
    if key not in ENTITIES: abort(404)
    model,title=ENTITIES[key]; q=request.args.get("q","").strip()
    rows=model.query.order_by(model.id.desc())
    if q:
        searchable=[c for c in model.__table__.columns if str(c.type).startswith("VARCHAR") or str(c.type).startswith("TEXT")]
        rows=rows.filter(or_(*[c.ilike(f"%{q}%") for c in searchable]))
    return render_template("operations/list.html", key=key,title=title,rows=rows.limit(100).all(),fields=FIELDS[key],query=q)
@operations.route("/<key>/new",methods=["GET","POST"])
@login_required
def create(key):
    allowed(key)
    writable()
    if key not in ENTITIES: abort(404)
    model,title=ENTITIES[key]
    if request.method=="POST":
        obj=model();
        if key=="incidents": obj.code=incident_code()
        assign(obj,key); db.session.add(obj); db.session.commit(); audit(f"Created {title} #{obj.id}"); flash(f"{title} recorded in command ledger.","success"); return redirect(url_for("operations.list_entity",key=key))
    return render_template("operations/form.html",key=key,title=title,fields=FIELDS[key],item=None,shelters=Shelter.query.all())
@operations.route("/<key>/<int:item_id>/edit",methods=["GET","POST"])
@login_required
def edit(key,item_id):
    allowed(key)
    writable()
    if key not in ENTITIES: abort(404)
    model,title=ENTITIES[key]; obj=db.get_or_404(model,item_id)
    if request.method=="POST": assign(obj,key); db.session.commit(); audit(f"Updated {title} #{item_id}"); flash("Command record updated.","success"); return redirect(url_for("operations.list_entity",key=key))
    return render_template("operations/form.html",key=key,title=title,fields=FIELDS[key],item=obj,shelters=Shelter.query.all())
@operations.route("/<key>/<int:item_id>/delete",methods=["POST"])
@login_required
def delete(key,item_id):
    allowed(key)
    writable()
    if key not in ENTITIES: abort(404)
    model,title=ENTITIES[key]; obj=db.get_or_404(model,item_id); db.session.delete(obj); db.session.commit(); audit(f"Deleted {title} #{item_id}"); flash("Record retired.","warning"); return redirect(url_for("operations.list_entity",key=key))
@operations.route("/map")
@login_required
def map_view(): allowed("map"); return render_template("operations/map.html",incidents=Incident.query.filter(Incident.latitude.isnot(None)).all(),shelters=Shelter.query.all())
@operations.route("/report/daily")
@login_required
def daily_report():
    allowed("reports"); buf=BytesIO(); c=canvas.Canvas(buf,pagesize=A4); c.setTitle("ResQ Command Daily Situation Report"); c.setFont("Helvetica-Bold",18); c.drawString(50,800,"ResQ Command | Daily Situation Report"); c.setFont("Helvetica",10); c.drawString(50,780,f"Generated: {datetime.utcnow():%Y-%m-%d %H:%M UTC}")
    y=740
    for label,value in [("Open incidents",Incident.query.filter(Incident.status!="Closed").count()),("Critical incidents",Incident.query.filter_by(severity="Critical").count()),("Victims registered",Victim.query.count()),("Shelter occupancy",sum(x.occupancy for x in Shelter.query.all()))]: c.drawString(60,y,f"{label}: {value}"); y-=24
    c.showPage(); c.save(); buf.seek(0); audit("Generated daily PDF report"); return send_file(buf,as_attachment=True,download_name="resq-daily-sitrep.pdf",mimetype="application/pdf")
