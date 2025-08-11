from flask import Flask

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Import blueprints
from routes.auth import auth_bp
from routes.bills import bills_bp
from routes.friends import friends_bp
from routes.schedule import schedule_bp
from routes.home import home_bp

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(bills_bp)
app.register_blueprint(friends_bp)
app.register_blueprint(schedule_bp)
app.register_blueprint(home_bp)

print(app.url_map)


if __name__ == "__main__":
    app.run(debug=True)