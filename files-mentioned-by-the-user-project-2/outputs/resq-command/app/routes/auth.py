from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User, LoginHistory
from app.services import audit
auth=Blueprint("auth", __name__)
@auth.route("/login", methods=["GET","POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("main.dashboard"))
    if request.method=="POST":
        user=User.query.filter_by(username=request.form.get("username", "").strip()).first()
        okay=bool(user and user.active and (not user.locked_until or user.locked_until < datetime.utcnow()) and bcrypt.check_password_hash(user.password_hash, request.form.get("password", "")))
        db.session.add(LoginHistory(user_id=user.id if user else None, success=okay, ip_address=request.remote_addr))
        if okay:
            user.failed_attempts=0; user.locked_until=None; db.session.commit(); login_user(user); session.permanent=True; audit("User login"); return redirect(request.args.get("next") or url_for("main.dashboard"))
        if user:
            user.failed_attempts += 1
            if user.failed_attempts >= 5: user.locked_until=datetime.utcnow()+timedelta(minutes=15)
        db.session.commit(); flash("Access denied. Verify credentials or wait for account lockout to expire.", "danger")
    return render_template("auth/login.html")
@auth.route("/logout")
@login_required
def logout(): audit("User logout"); logout_user(); flash("Secure session closed.","info"); return redirect(url_for("main.index"))
@auth.route("/users/new", methods=["GET","POST"])
@login_required
def register():
    if not current_user.has_permission("users"): flash("Administrator authorization required.","danger"); return redirect(url_for("main.dashboard"))
    from app.models import Role, Department
    if request.method=="POST":
        if len(request.form["password"]) < 12 or not any(x.isdigit() for x in request.form["password"]): flash("Password requires at least 12 characters and a number.","danger")
        elif User.query.filter((User.username==request.form["username"]) | (User.email==request.form["email"])).first(): flash("Username or email already exists.","danger")
        else:
            u=User(username=request.form["username"].strip(),email=request.form["email"].strip().lower(),password_hash=bcrypt.generate_password_hash(request.form["password"]).decode(),role_id=int(request.form["role_id"]),department_id=request.form.get("department_id") or None); db.session.add(u); db.session.commit(); audit(f"Created user {u.username}"); flash("User registered.","success"); return redirect(url_for("auth.register"))
    return render_template("auth/register.html", roles=Role.query.all(), departments=Department.query.all())
