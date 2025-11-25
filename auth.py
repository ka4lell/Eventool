from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

base_head = """
<!DOCTYPE html>
<html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><script src=\"https://cdn.tailwindcss.com\"></script><title>Auth</title></head><body class=\"bg-gray-50\"><div class=\"max-w-md mx-auto p-6\">"""
base_foot = """</div></body></html>"""


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")
        if not nombre or not email or not password:
            flash("Datos incompletos", "error")
            return redirect(url_for("auth.register"))
        if db.session.execute(db.select(User).filter_by(email=email)).scalar():
            flash("Email ya registrado", "error")
            return redirect(url_for("auth.register"))
        u = User(
            nombre=nombre,
            email=email,
            password=generate_password_hash(password),
            rol="voluntario",
        )
        db.session.add(u)
        db.session.commit()
        flash("Registro exitoso", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = db.session.execute(db.select(User).filter_by(email=email)).scalar()
        if not user or not check_password_hash(user.password, password):
            flash("Credenciales inválidas", "error")
            return redirect(url_for("auth.login"))
        login_user(user)
        flash("Bienvenido", "success")
        return redirect(url_for("events.list_events"))
    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada", "success")
    return redirect(url_for("auth.login"))
