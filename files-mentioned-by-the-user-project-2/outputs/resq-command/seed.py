from app import create_app, db, bcrypt
from app.models import *
app=create_app()
with app.app_context():
    db.create_all()
    if not Role.query.first():
        all_ops="incidents,resources,teams,shelters,victims,vehicles,hospitals,notices,map,reports"
        admin=Role(name="System Administrator",permissions="users,"+all_ops)
        commander=Role(name="Emergency Commander",permissions=all_ops)
        observer=Role(name="Read Only Observer",permissions=all_ops)
        incident_manager=Role(name="Incident Manager",permissions=all_ops)
        medical=Role(name="Medical Team",permissions="victims,hospitals,resources,incidents,map,reports")
        fire=Role(name="Fire Department",permissions="incidents,teams,vehicles,resources,map,reports")
        police=Role(name="Police Department",permissions="incidents,teams,vehicles,victims,map,reports")
        rescue=Role(name="Search & Rescue Team",permissions="incidents,teams,victims,resources,map,reports")
        volunteer=Role(name="Volunteer",permissions="victims,shelters,resources,notices,map")
        shelter_manager=Role(name="Shelter Manager",permissions="shelters,victims,resources,notices,map,reports")
        dept=Department(name="Emergency Operations Center",contact="112",status="Operational")
        db.session.add_all([admin,commander,observer,incident_manager,medical,fire,police,rescue,volunteer,shelter_manager,dept]); db.session.flush()
        db.session.add(User(username="Rishi",email="rishi@resq.local",password_hash=bcrypt.generate_password_hash("rishi@157505").decode(),role_id=admin.id,department_id=dept.id))
        db.session.add_all([
          Incident(code="INC-20260727-0001",category="Flood",severity="Critical",location="River District, Sector 4",description="Rapid river rise affecting low-lying residential blocks.",status="Active",victims=38,assigned_team="Swiftwater Alpha",reported_by="District Control",latitude=28.6139,longitude=77.2090),
          Incident(code="INC-20260727-0002",category="Structural Fire",severity="High",location="Industrial Zone, Gate 3",description="Warehouse fire; evacuation and fire suppression in progress.",status="Contained",victims=4,assigned_team="Fire Unit 7",reported_by="Fire Dispatch",latitude=28.6304,longitude=77.2177),
          Team(name="Swiftwater Alpha",kind="Search & Rescue",members=12,availability="Deployed",contact="VHF 14",mission="River District evacuation"),Team(name="Fire Unit 7",kind="Fire Department",members=9,availability="Deployed",contact="VHF 06",mission="Industrial Zone fire"),
          Resource(name="Emergency drinking water",category="Water",stock=12000,allocated=3400,unit="litres",warehouse="Central Depot"),Resource(name="Trauma medical kits",category="Medicine",stock=420,allocated=90,unit="kits",warehouse="Medical Annex"),
          Shelter(name="Civic Sports Hall",location="North Ward",capacity=650,occupancy=208,food_status="Adequate",medical_support="Available",contact="+91 000 000 112"),Shelter(name="Community School 12",location="River District",capacity=400,occupancy=311,food_status="Limited",medical_support="Available",contact="+91 000 000 113"),
          Vehicle(identifier="AMB-21",type="Ambulance",status="Available",fuel_level=84,current_location="Central Hospital"),Vehicle(identifier="FIRE-07",type="Fire Truck",status="Deployed",fuel_level=61,current_location="Industrial Zone"),
          Hospital(name="Central Trauma Hospital",location="Civic Avenue",capacity=300,occupied=218,emergency_contact="112",status="Operational"),
          Notice(title="Flood response escalation",body="All department leads confirm shift readiness and equipment state by 18:00.",level="High",audience="All Departments")])
        db.session.commit(); print("Seed complete. Login: Rishi / rishi@157505")
    else:
        if not User.query.filter_by(username="Rishi").first():
            admin_role=Role.query.filter_by(name="System Administrator").first()
            dept=Department.query.filter_by(name="Emergency Operations Center").first()
            if admin_role and dept:
                db.session.add(User(username="Rishi",email="rishi@resq.local",password_hash=bcrypt.generate_password_hash("rishi@157505").decode(),role_id=admin_role.id,department_id=dept.id))
                db.session.commit()
                print("Added default login: Rishi / rishi@157505")
            else:
                print("Roles or department missing; default user not created.")
        else:
            print("Default user already exists.")
