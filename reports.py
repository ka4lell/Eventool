from flask import Blueprint, render_template, Response, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Event, Enrollment, Attendance, Certificate

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


def can_view_reports():
    return current_user.is_authenticated and current_user.rol in [
        "administrador",
        "coordinador",
    ]


@reports_bp.route("/")
@login_required
def index():
    if not can_view_reports():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))

    eventos = db.session.execute(db.select(Event)).scalars().all()
    ev_rows = []
    for e in eventos:
        enrolls = (
            db.session.execute(db.select(Enrollment).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        assists = (
            db.session.execute(db.select(Attendance).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        certs = (
            db.session.execute(db.select(Certificate).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        ev_rows.append(
            {
                "evento": e,
                "inscritos": len(enrolls),
                "asistencias": len(assists),
                "certificados": len(certs),
            }
        )

    voluntarios = (
        db.session.execute(db.select(User).filter_by(rol="voluntario")).scalars().all()
    )
    vol_rows = []
    for v in voluntarios:
        assists = (
            db.session.execute(db.select(Attendance).filter_by(id_voluntario=v.id))
            .scalars()
            .all()
        )
        enrolls = (
            db.session.execute(db.select(Enrollment).filter_by(id_voluntario=v.id))
            .scalars()
            .all()
        )
        certs = (
            db.session.execute(db.select(Certificate).filter_by(id_voluntario=v.id))
            .scalars()
            .all()
        )
        hours = len(assists)
        rating = len(assists) * 2 + len(enrolls)
        vol_rows.append(
            {
                "voluntario": v,
                "asistencias": len(assists),
                "horas": hours,
                "certificados": len(certs),
                "rating": rating,
            }
        )

    vol_rows.sort(key=lambda r: r["rating"], reverse=True)

    return render_template("reports/index.html", ev_rows=ev_rows, vol_rows=vol_rows)


@reports_bp.route("/events.csv")
@login_required
def events_csv():
    if not can_view_reports():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))

    eventos = db.session.execute(db.select(Event)).scalars().all()
    lines = ["Evento,Fecha,Inscritos,Asistencias,Certificados"]
    for e in eventos:
        ins = len(
            db.session.execute(db.select(Enrollment).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        asis = len(
            db.session.execute(db.select(Attendance).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        cert = len(
            db.session.execute(db.select(Certificate).filter_by(id_evento=e.id))
            .scalars()
            .all()
        )
        lines.append(f"{e.nombre_evento},{e.fecha.isoformat()},{ins},{asis},{cert}")
    csv = "\n".join(lines)

    return Response(csv, mimetype="text/csv")


@reports_bp.route("/volunteers.csv")
@login_required
def volunteers_csv():
    if not can_view_reports():
        flash("Sin permiso", "error")
        return redirect(url_for("events.list_events"))

    vols = (
        db.session.execute(db.select(User).filter_by(rol="voluntario")).scalars().all()
    )
    lines = ["Voluntario,Email,Asistencias,Horas,Certificados,Rating"]
    for v in vols:
        asis = len(
            db.session.execute(db.select(Attendance).filter_by(id_voluntario=v.id))
            .scalars()
            .all()
        )
        enrolls = len(
            db.session.execute(db.select(Enrollment).filter_by(id_voluntario=v.id))
            .scalars()
            .all()
        )
        cert = len(
            db.session.execute(db.select(Certificate).filter_by(id_voluntario=v.id))
            .scalars()
            .all()
        )
        hours = asis
        rating = asis * 2 + enrolls
        lines.append(f"{v.nombre},{v.email},{asis},{hours},{cert},{rating}")
    csv = "\n".join(lines)

    return Response(csv, mimetype="text/csv")
