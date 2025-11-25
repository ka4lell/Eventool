from flask import Flask, render_template
from flask_login import LoginManager
from models import db, User
from auth import auth_bp
from events import events_bp
from activities import activities_bp
from attendance import attendance_bp
from certificates import certificates_bp
from reports import reports_bp
from users import users_bp
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")

database_url = os.environ.get("DATABASE_URL")
if database_url:
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    db_engine = os.environ.get("DB_ENGINE", "sqlite").lower()
    if db_engine == "mysql":
        mysql_user = os.environ.get("MYSQL_USER", "root")
        mysql_password = os.environ.get("MYSQL_PASSWORD", "")
        mysql_host = os.environ.get("MYSQL_HOST", "localhost")
        mysql_port = os.environ.get("MYSQL_PORT", "3306")
        mysql_db = os.environ.get("MYSQL_DB", "ong")
        app.config["SQLALCHEMY_DATABASE_URI"] = (
            f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_db}?charset=utf8mb4"
        )
    else:
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ong.db"

app.config["SQLALCHEMY_TRACKING_MODIFICATIONS"] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


app.register_blueprint(auth_bp)
app.register_blueprint(events_bp)
app.register_blueprint(activities_bp)
app.register_blueprint(attendance_bp)
app.register_blueprint(certificates_bp)
app.register_blueprint(reports_bp)
app.register_blueprint(users_bp)


@app.route("/")
def index():
    return render_template("index.html")


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
