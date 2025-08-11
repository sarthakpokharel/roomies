from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import json
import os
import uuid
from datetime import datetime

schedule_bp = Blueprint("schedule", __name__, url_prefix="/schedule")

DATA_FILE = "data.json"

def read_data():
    if not os.path.exists(DATA_FILE):
        return {"USERS": {}, "FRIENDS": {}, "SCHEDULES": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def write_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def generate_id():
    return str(uuid.uuid4())

@schedule_bp.route("", methods=["GET", "POST"])
def schedule():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    data = read_data()
    username = session["username"]
    FRIENDS = data.get("FRIENDS", {})
    SCHEDULES = data.setdefault("SCHEDULES", {})
    user_schedules = SCHEDULES.get(username, [])

    if request.method == "POST":
        title = request.form.get("title")
        datetime_str = request.form.get("datetime")
        assigned_to = request.form.getlist("assigned_to")

        if not title or not datetime_str:
            flash("Please fill all schedule details.", "danger")
        else:
            try:
                datetime_obj = datetime.fromisoformat(datetime_str)
            except ValueError:
                flash("Invalid date/time format.", "danger")
                return redirect(url_for("schedule.schedule"))

            schedule_entry = {
                "id": generate_id(),
                "title": title,
                "datetime": datetime_str,
                "assigned_to": assigned_to if assigned_to else [username]
            }
            user_schedules.append(schedule_entry)
            SCHEDULES[username] = user_schedules
            write_data(data)
            flash("Schedule entry added!", "success")
            return redirect(url_for("schedule.schedule"))

    friends = FRIENDS.get(username, [])
    return render_template("schedule.html", username=username, schedules=user_schedules, friends=friends)
