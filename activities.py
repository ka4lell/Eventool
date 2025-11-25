from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Activity, Event
from datetime import datetime

activities_bp = Blueprint("activities", __name__, url_prefix="/activities")


def can_manage():
    return current_user.is_authenticated and current_user.rol in [
        "administrador",
        "coordinador",
    ]


base_head = """
<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><script src=\"https://cdn.tailwindcss.com\"></script><title>Actividades</title></head><body class=\"bg-gray-50\"><div class=\"max-w-4xl mx-auto p-6\">"""
base_foot = """</div></body></html>"""


@activities_bp.route("/")
@login_required
def list_activities():
    acts = (
        db.session.execute(db.select(Activity).order_by(Activity.hora_inicio.desc()))
        .scalars()
        .all()
    )
    # Map event id to name for display
    evs = db.session.execute(db.select(Event)).scalars().all()
    event_names = {e.id: e.nombre_evento for e in evs}
    enrolled = set()
    marked = set()
    if current_user.is_authenticated and current_user.rol == "voluntario":
        from models import Enrollment, Attendance

        regs = (
            db.session.execute(
                db.select(Enrollment).filter_by(id_voluntario=current_user.id)
            )
            .scalars()
            .all()
        )
        enrolled = {r.id_evento for r in regs}
        att = (
            db.session.execute(
                db.select(Attendance).filter_by(id_voluntario=current_user.id)
            )
            .scalars()
            .all()
        )
        marked = {a.id_evento for a in att}
    from datetime import datetime

    today = datetime.today().date()
    now = datetime.now()
    return render_template(
        "activities/list.html",
        actividades=acts,
        can_manage=can_manage(),
        enrolled=enrolled,
        marked=marked,
        today=today,
        now=now,
        event_names=event_names,
    )


@activities_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_activity():
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("activities.list_activities"))
    eventos = db.session.execute(db.select(Event)).scalars().all()
    if request.method == "POST":
        id_evento = int(request.form.get("id_evento"))
        descripcion = request.form.get("descripcion")
        hora_inicio = request.form.get("hora_inicio")
        hora_fin = request.form.get("hora_fin")
        a = Activity(
            id_evento=id_evento,
            descripcion=descripcion,
            hora_inicio=datetime.fromisoformat(hora_inicio) if hora_inicio else None,
            hora_fin=datetime.fromisoformat(hora_fin) if hora_fin else None,
        )
        db.session.add(a)
        db.session.commit()
        flash("Actividad creada", "success")
        return redirect(url_for("activities.list_activities"))
    return render_template("activities/form.html", actividad=None, eventos=eventos)


@activities_bp.route("/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_activity(id):
    a = db.session.get(Activity, id)
    if not a:
        flash("No existe", "error")
        return redirect(url_for("activities.list_activities"))
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("activities.list_activities"))
    eventos = db.session.execute(db.select(Event)).scalars().all()
    if request.method == "POST":
        a.id_evento = int(request.form.get("id_evento"))
        a.descripcion = request.form.get("descripcion")
        hi = request.form.get("hora_inicio")
        hf = request.form.get("hora_fin")
        a.hora_inicio = datetime.fromisoformat(hi) if hi else None
        a.hora_fin = datetime.fromisoformat(hf) if hf else None
        db.session.commit()
        flash("Actividad actualizada", "success")
        return redirect(url_for("activities.list_activities"))
    return render_template("activities/form.html", actividad=a, eventos=eventos)


@activities_bp.route("/<int:id>/delete", methods=["POST"])
@login_required
def delete_activity(id):
    if not can_manage():
        flash("Sin permiso", "error")
        return redirect(url_for("activities.list_activities"))
    a = db.session.get(Activity, id)
    if a:
        db.session.delete(a)
        db.session.commit()
        flash("Actividad eliminada", "success")
    return redirect(url_for("activities.list_activities"))
