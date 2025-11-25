from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Attendance, Event, User
from datetime import datetime

attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")

base_head = """
<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><script src=\"https://cdn.tailwindcss.com\"></script><title>Asistencia</title></head><body class=\"bg-gray-50\"><div class=\"max-w-4xl mx-auto p-6\">"""
base_foot = """</div></body></html>"""


@attendance_bp.route("/event/<int:event_id>")
@login_required
def event_attendance(event_id):
    e = db.session.get(Event, event_id)
    if not e:
        flash("Evento no existe", "error")
        return redirect(url_for("events.list_events"))

    rows = (
        db.session.execute(
            db.select(Attendance)
            .filter_by(id_evento=event_id)
            .order_by(Attendance.hora_registro.desc())
        )
        .scalars()
        .all()
    )
    display_rows = []
    for r in rows:
        u = db.session.get(User, r.id_voluntario)
        display_rows.append(
            {
                "user": u,
                "estado": r.estado,
                "hora_registro": r.hora_registro,
            }
        )
    exists = None
    if current_user.is_authenticated:
        exists = db.session.execute(
            db.select(Attendance).filter_by(
                id_evento=event_id, id_voluntario=current_user.id
            )
        ).scalar()

    return render_template(
        "attendance/event.html", e=e, rows=display_rows, already_marked=bool(exists)
    )


@attendance_bp.route("/mark/<int:event_id>", methods=["POST"])
@login_required
def mark(event_id):
    if current_user.rol != "voluntario":
        flash("Solo voluntarios", "error")
        return redirect(url_for("attendance.event_attendance", event_id=event_id))

    exists = db.session.execute(
        db.select(Attendance).filter_by(
            id_evento=event_id, id_voluntario=current_user.id
        )
    ).scalar()
    if exists:
        flash("Ya registraste asistencia en este evento", "error")
        return redirect(url_for("attendance.event_attendance", event_id=event_id))

    r = Attendance(
        id_evento=event_id,
        id_voluntario=current_user.id,
        estado="asistio",
        hora_registro=datetime.utcnow(),
    )
    db.session.add(r)
    db.session.commit()
    flash("Registro de asistencia agregado", "success")

    return redirect(url_for("attendance.event_attendance", event_id=event_id))
