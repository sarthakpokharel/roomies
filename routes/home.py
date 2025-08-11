from flask import Blueprint, render_template, request, session, redirect, url_for
import json
import os

home_bp = Blueprint("home", __name__, url_prefix="")

DATA_FILE = "data.json"

def read_data():
    if not os.path.exists(DATA_FILE):
        return {"USERS": {}, "FRIENDS": {}, "FRIEND_REQUESTS": {}, "BILLS": {}, "SCHEDULES": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

@home_bp.route("/")
def home():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    data = read_data()
    USERS = data.get("USERS", {})
    FRIENDS = data.get("FRIENDS", {})
    FRIEND_REQUESTS = data.get("FRIEND_REQUESTS", {})
    BILLS = data.get("BILLS", {})
    SCHEDULES = data.get("SCHEDULES", {})

    username = session["username"]
    query = request.args.get("q", "").strip().lower()

    if query:
        search_results = [u for u in USERS if query in u.lower() and u != username]
    else:
        search_results = []

    # Gather bills involving user
    user_bills = []
    for bills_list in BILLS.values():
        for bill in bills_list:
            if username in bill.get("participants", []) or bill.get("paid_by") == username:
                user_bills.append(bill)

    # Gather schedules involving user
    user_schedules = []
    for schedules_list in SCHEDULES.values():
        for sched in schedules_list:
            if username in sched.get("assigned_to", []):
                user_schedules.append(sched)

    return render_template(
        "home.html",
        username=username,
        friends=FRIENDS.get(username, []),
        requests=FRIEND_REQUESTS.get(username, []),
        search_results=search_results,
        bills=user_bills,
        schedules=user_schedules
    )
