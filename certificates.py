from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_from_directory,
)
from flask_login import login_required, current_user
from models import db, Certificate, Event, Attendance, User
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
import os

certificates_bp = Blueprint("certificates", __name__, url_prefix="/certificates")

base_head = """
<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><script src=\"https://cdn.tailwindcss.com\"></script><title>Certificados</title></head><body class=\"bg-gray-50\"><div class=\"max-w-4xl mx-auto p-6\">"""
base_foot = """</div></body></html>"""


def can_view_all():
    return current_user.is_authenticated and current_user.rol in [
        "administrador",
        "coordinador",
    ]


CERT_DIR = os.path.join("static", "certificados")


@certificates_bp.route("/")
@login_required
def list_certificates():
    q = db.select(Certificate)
    if not can_view_all():
        q = q.filter(Certificate.id_voluntario == current_user.id)
    certs = (
        db.session.execute(q.order_by(Certificate.fecha_emision.desc())).scalars().all()
    )
    return render_template(
        "certificates/list.html", certs=certs, can_view=can_view_all()
    )


@certificates_bp.route("/generate/<int:event_id>/<int:user_id>", methods=["POST"])
@login_required
def generate(event_id, user_id):
    if not can_view_all():
        flash("Sin permiso", "error")
        return redirect(url_for("certificates.list_certificates"))
    horas = len(
        db.session.execute(
            db.select(Attendance).filter_by(id_evento=event_id, id_voluntario=user_id)
        )
        .scalars()
        .all()
    )
    if horas < 1:
        flash("El voluntario no cumple asistencia mínima", "error")
        return redirect(url_for("events.attendees", id=event_id))
    os.makedirs(CERT_DIR, exist_ok=True)
    filename = f"cert_{event_id}_{user_id}_{date.today().isoformat()}.pdf"
    filepath = os.path.join(CERT_DIR, filename)
    user = db.session.get(User, user_id)
    event = db.session.get(Event, event_id)
    _render_certificate_pdf(
        filepath, user.nombre, user.email, event.nombre_evento, event.fecha, horas
    )
    c = Certificate(
        id_evento=event_id,
        id_voluntario=user_id,
        horas_trabajadas=horas,
        archivo_pdf=filename,
        fecha_emision=date.today(),
    )
    db.session.add(c)
    db.session.commit()
    flash("Certificado generado", "success")
    return redirect(url_for("certificates.list_certificates"))


def _render_certificate_pdf(path, nombre, email, evento, fecha_evento, horas):
    can = canvas.Canvas(path, pagesize=A4)
    w, h = A4
    can.setTitle("Certificado de Participación")
    can.setFont("Helvetica-Bold", 20)
    can.drawCentredString(w / 2, h - 3 * cm, "Certificado de Participación")
    can.setFont("Helvetica", 12)
    text = can.beginText(3 * cm, h - 5 * cm)
    text.setLeading(18)
    text.textLine(f"Se certifica que: {nombre} ({email})")
    text.textLine(f"Participó en el evento: {evento}")
    text.textLine(f"Fecha del evento: {fecha_evento}")
    text.textLine(f"Horas registradas: {horas}")
    text.textLine(f"Fecha de emisión: {date.today().isoformat()}")
    can.drawText(text)
    can.setFont("Helvetica-Oblique", 10)
    can.drawString(
        3 * cm, 2 * cm, "Plataforma ONG • Certificado generado automáticamente"
    )
    can.showPage()
    can.save()


@certificates_bp.route("/download/<int:cert_id>")
@login_required
def download(cert_id):
    cert = db.session.get(Certificate, cert_id)
    if not cert or not cert.archivo_pdf:
        flash("Certificado no disponible", "error")
        return redirect(url_for("certificates.list_certificates"))
    return send_from_directory(CERT_DIR, cert.archivo_pdf, as_attachment=True)
