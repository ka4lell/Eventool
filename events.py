from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Event, Enrollment, Attendance, User
from datetime import datetime

events_bp = Blueprint("events", __name__, url_prefix="/events")


def can_manage():
    return current_user.is_authenticated and current_user.rol in [
        "administrador",
        "coordinador",
    ]


base_head = """
<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><script src=\"https://cdn.tailwindcss.com\"></script><title>Eventos</title></head><body class=\"bg-gray-50\"><div class=\"max-w-4xl mx-auto p-6\">"""
base_foot = """</div></body></html>"""


@events_bp.route("/")
@login_required
def list_events():
    eventos = (
        db.session.execute(db.select(Event).order_by(Event.fecha.desc()))
        .scalars()
        .all()
    )
    counts = {
        e.id: len(
            db.session.execute(db.select(Enrollment).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        for e in eventos
    }
    enrolled = set()
    if current_user.rol == "voluntario":
        rows = (
            db.session.execute(
                db.select(Enrollment).filter_by(id_voluntario=current_user.id)
            )
            .scalars()
            .all()
        )
        enrolled = {r.id_evento for r in rows}
        att_rows = (
            db.session.execute(
                db.select(Attendance).filter_by(id_voluntario=current_user.id)
            )
            .scalars()
            .all()
        )
        marked = {a.id_evento for a in att_rows}
    else:
        marked = set()
    today = datetime.today().date()

    return render_template(
        "events/list.html",
        eventos=eventos,
        can_manage=can_manage(),
        counts=counts,
        enrolled=enrolled,
        marked=marked,
        today=today,
    )


@events_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_event():
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))

    if request.method == "POST":
        nombre = request.form.get("nombre_evento")
        fecha = request.form.get("fecha")
        lugar = request.form.get("lugar")
        descripcion = request.form.get("descripcion")
        capacidad = request.form.get("capacidad") or 0
        e = Event(
            nombre_evento=nombre,
            fecha=datetime.strptime(fecha, "%Y-%m-%d").date(),
            lugar=lugar,
            descripcion=descripcion,
            capacidad=int(capacidad),
        )
        db.session.add(e)
        db.session.commit()
        flash("Evento creado", "success")
        return redirect(url_for("events.list_events"))
    return render_template("events/form.html", event=None)


@events_bp.route("/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_event(id):
    e = db.session.get(Event, id)
    if not e:
        flash("No existe", "error")
        return redirect(url_for("events.list_events"))
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))
    if request.method == "POST":
        e.nombre_evento = request.form.get("nombre_evento")
        e.fecha = datetime.strptime(request.form.get("fecha"), "%Y-%m-%d").date()
        e.lugar = request.form.get("lugar")
        e.descripcion = request.form.get("descripcion")
        e.capacidad = int(request.form.get("capacidad") or 0)
        db.session.commit()
        flash("Evento actualizado", "success")
        return redirect(url_for("events.list_events"))
    return render_template("events/form.html", event=e)


@events_bp.route("/<int:id>/enroll", methods=["POST"])
@login_required
def enroll(id):
    if current_user.rol != "voluntario":
        flash("Solo voluntarios", "error")
        return redirect(url_for("events.list_events"))
    e = db.session.get(Event, id)
    if not e:
        flash("Evento no existe", "error")
        return redirect(url_for("events.list_events"))
    current = len(
        db.session.execute(db.select(Enrollment).filter_by(id_evento=id))
        .scalars()
        .all()
    )
    if e.capacidad and current >= e.capacidad:
        flash("Cupo completo", "error")
        return redirect(url_for("events.list_events"))
    exists = db.session.execute(
        db.select(Enrollment).filter_by(id_evento=id, id_voluntario=current_user.id)
    ).scalar()
    if exists:
        flash("Ya inscrito", "error")
        return redirect(url_for("events.list_events"))
    en = Enrollment(id_evento=id, id_voluntario=current_user.id)
    db.session.add(en)
    db.session.commit()
    flash("Inscripción realizada", "success")
    return redirect(url_for("events.list_events"))


@events_bp.route("/<int:id>/unenroll", methods=["POST"])
@login_required
def unenroll(id):
    if current_user.rol != "voluntario":
        flash("Solo voluntarios", "error")
        return redirect(url_for("events.list_events"))
    row = db.session.execute(
        db.select(Enrollment).filter_by(id_evento=id, id_voluntario=current_user.id)
    ).scalar()
    if row:
        db.session.delete(row)
        db.session.commit()
        flash("Inscripción cancelada", "success")
    return redirect(url_for("events.list_events"))


@events_bp.route("/<int:id>/attendees")
@login_required
def attendees(id):
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))
    e = db.session.get(Event, id)
    if not e:
        flash("Evento no existe", "error")
        return redirect(url_for("events.list_events"))
    regs = (
        db.session.execute(db.select(Enrollment).filter_by(id_evento=id))
        .scalars()
        .all()
    )
    rows = []
    for r in regs:
        user = db.session.get(User, r.id_voluntario)
        att_q = (
            db.session.execute(
                db.select(Attendance).filter_by(
                    id_evento=id, id_voluntario=r.id_voluntario
                )
            )
            .scalars()
            .all()
        )
        count = len(att_q)
        last = att_q[0].hora_registro if att_q else None
        rows.append(
            {"user": user, "creada_en": r.creada_en, "count": count, "last": last}
        )
    return render_template("events/attendees.html", e=e, rows=rows)


@events_bp.route("/<int:id>/delete", methods=["POST"])
@login_required
def delete_event(id):
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))
    e = db.session.get(Event, id)
    if e:
        db.session.delete(e)
        db.session.commit()
        flash("Evento eliminado", "success")
    return redirect(url_for("events.list_events"))
