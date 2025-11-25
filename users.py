from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Event, Enrollment, Attendance, Certificate
from werkzeug.security import generate_password_hash

users_bp = Blueprint("users", __name__, url_prefix="/users")


def is_admin():
    return current_user.is_authenticated and current_user.rol == "administrador"


@users_bp.route("/")
@login_required
def list_users():
    if not is_admin():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))

    users = db.session.execute(db.select(User).order_by(User.nombre)).scalars().all()

    return render_template("users/list.html", users=users)


@users_bp.route("/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_user(id):
    if not is_admin():
        flash("Sin permiso", "error")
        return redirect(url_for("users.list_users"))

    u = db.session.get(User, id)
    if not u:
        flash("Usuario no existe", "error")
        return redirect(url_for("users.list_users"))

    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")
        new_role = request.form.get("rol")

        if (
            not nombre
            or not email
            or new_role
            not in [
                "administrador",
                "coordinador",
                "voluntario",
            ]
        ):
            flash("Datos inválidos", "error")
            return redirect(url_for("users.edit_user", id=id))

        if email != u.email:
            exists = db.session.execute(db.select(User).filter_by(email=email)).scalar()
            if exists:
                flash("Email ya registrado", "error")
                return redirect(url_for("users.edit_user", id=id))

        u.nombre = nombre
        u.email = email
        u.rol = new_role
        if password:
            u.password = generate_password_hash(password)
        db.session.commit()
        flash("Usuario actualizado", "success")

        return redirect(url_for("users.list_users"))

    return render_template("users/form.html", user=u)


@users_bp.route("/<int:id>/delete", methods=["POST"])
@login_required
def delete_user(id):
    if not is_admin():
        flash("Sin permiso", "error")
        return redirect(url_for("users.list_users"))

    if id == current_user.id:
        flash("No puede eliminar su propia cuenta", "error")
        return redirect(url_for("users.list_users"))

    u = db.session.get(User, id)
    if u:
        db.session.delete(u)
        db.session.commit()
        flash("Usuario eliminado", "success")
    else:
        flash("Usuario no existe", "error")

    return redirect(url_for("users.list_users"))


@users_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_user():
    if not is_admin():
        flash("Sin permiso", "error")
        return redirect(url_for("users.list_users"))

    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")
        rol = request.form.get("rol")
        if (
            not nombre
            or not email
            or not password
            or rol
            not in [
                "administrador",
                "coordinador",
                "voluntario",
            ]
        ):
            flash("Datos inválidos", "error")
            return redirect(url_for("users.create_user"))

        if db.session.execute(db.select(User).filter_by(email=email)).scalar():
            flash("Email ya registrado", "error")
            return redirect(url_for("users.create_user"))

        u = User(
            nombre=nombre,
            email=email,
            password=generate_password_hash(password),
            rol=rol,
        )
        db.session.add(u)
        db.session.commit()
        flash("Usuario creado", "success")

        return redirect(url_for("users.list_users"))

    return render_template("users/form.html", user=None)


@users_bp.route("/profile")
@login_required
def profile():
    if current_user.rol != "voluntario":
        flash("Perfil disponible para voluntarios", "error")
        return redirect(url_for("events.list_events"))

    enrolls = (
        db.session.execute(
            db.select(Enrollment).filter_by(id_voluntario=current_user.id)
        )
        .scalars()
        .all()
    )
    event_map = {e.id: e for e in db.session.execute(db.select(Event)).scalars().all()}
    assists = (
        db.session.execute(
            db.select(Attendance).filter_by(id_voluntario=current_user.id)
        )
        .scalars()
        .all()
    )
    certs = (
        db.session.execute(
            db.select(Certificate).filter_by(id_voluntario=current_user.id)
        )
        .scalars()
        .all()
    )
    hours = len(assists)
    enrolled_rows = []
    for en in enrolls:
        ev = event_map.get(en.id_evento)
        if not ev:
            continue
        enrolled_rows.append(
            {"id_evento": en.id_evento, "evento": ev, "creada_en": en.creada_en}
        )
    stats = {
        "events_count": len(enrolled_rows),
        "cert_count": len(certs),
        "hours": hours,
    }
    return render_template(
        "users/profile.html",
        user=current_user,
        hours=hours,
        enrolled_rows=enrolled_rows,
        certs=certs,
        stats=stats,
    )
