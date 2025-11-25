from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, date

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "usuarios"
    id = db.Column("id_usuario", db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False)
    puntuacion = db.Column(db.Integer, default=0)


class Event(db.Model):
    __tablename__ = "eventos"
    id = db.Column("id_evento", db.Integer, primary_key=True)
    nombre_evento = db.Column(db.String(150), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    lugar = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    capacidad = db.Column(db.Integer, default=0)
    actividades = db.relationship(
        "Activity", backref="event", cascade="all, delete-orphan"
    )


class Activity(db.Model):
    __tablename__ = "actividades"
    id = db.Column("id_actividad", db.Integer, primary_key=True)
    id_evento = db.Column(
        db.Integer, db.ForeignKey("eventos.id_evento"), nullable=False
    )
    descripcion = db.Column(db.Text)
    hora_inicio = db.Column(db.DateTime)
    hora_fin = db.Column(db.DateTime)


class UserActivity(db.Model):
    __tablename__ = "usuarios_actividades"
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(
        db.Integer, db.ForeignKey("usuarios.id_usuario"), nullable=False
    )
    id_actividad = db.Column(
        db.Integer, db.ForeignKey("actividades.id_actividad"), nullable=False
    )


class Attendance(db.Model):
    __tablename__ = "asistencias"
    id = db.Column("id_asistencia", db.Integer, primary_key=True)
    id_evento = db.Column(
        db.Integer, db.ForeignKey("eventos.id_evento"), nullable=False
    )
    id_voluntario = db.Column(
        db.Integer, db.ForeignKey("usuarios.id_usuario"), nullable=False
    )
    estado = db.Column(db.String(20), nullable=False)
    hora_registro = db.Column(db.DateTime, default=datetime.utcnow)


class Certificate(db.Model):
    __tablename__ = "certificados"
    id = db.Column("id_certificado", db.Integer, primary_key=True)
    id_voluntario = db.Column(
        db.Integer, db.ForeignKey("usuarios.id_usuario"), nullable=False
    )
    id_evento = db.Column(
        db.Integer, db.ForeignKey("eventos.id_evento"), nullable=False
    )
    horas_trabajadas = db.Column(db.Integer, default=0)
    archivo_pdf = db.Column(db.String(255))
    fecha_emision = db.Column(db.Date, default=date.today)
    evento = db.relationship("Event", backref="certificados")


class Enrollment(db.Model):
    __tablename__ = "inscripciones"
    id = db.Column(db.Integer, primary_key=True)
    id_evento = db.Column(
        db.Integer, db.ForeignKey("eventos.id_evento"), nullable=False
    )
    id_voluntario = db.Column(
        db.Integer, db.ForeignKey("usuarios.id_usuario"), nullable=False
    )
    creada_en = db.Column(db.DateTime, default=datetime.utcnow)
