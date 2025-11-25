import os
from werkzeug.security import generate_password_hash
from app import app
from models import db, User


def seed_admin():
    nombre = os.environ.get("ADMIN_NAME", "Administrador")
    email = os.environ.get("ADMIN_EMAIL", "admin@ong.local")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    with app.app_context():
        db.create_all()
        exists = db.session.execute(db.select(User).filter_by(email=email)).scalar()
        if not exists:
            u = User(
                nombre=nombre,
                email=email,
                password=generate_password_hash(password),
                rol="administrador",
            )
            db.session.add(u)
            db.session.commit()


if __name__ == "__main__":
    seed_admin()
