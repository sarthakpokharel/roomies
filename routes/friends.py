from flask import Blueprint, render_template, redirect, url_for, session, flash
import json
import os

friends_bp = Blueprint("friends", __name__, url_prefix="/friends")

DATA_FILE = "data.json"

def read_data():
    if not os.path.exists(DATA_FILE):
        return {"USERS": {}, "FRIENDS": {}, "FRIEND_REQUESTS": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def write_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

@friends_bp.route("/send_request/<to_user>")
def send_request(to_user):
    current_user = session.get("username")
    if not current_user:
        return redirect(url_for("auth.login"))

    data = read_data()
    USERS = data.get("USERS", {})
    FRIEND_REQUESTS = data.setdefault("FRIEND_REQUESTS", {})
    FRIENDS = data.setdefault("FRIENDS", {})

    if to_user not in USERS:
        flash("User not found.", "danger")
    elif to_user == current_user:
        flash("You can't send a friend request to yourself.", "danger")
    elif current_user in FRIENDS.get(to_user, []):
        flash("You are already friends.", "info")
    else:
        FRIEND_REQUESTS.setdefault(to_user, [])
        if current_user not in FRIEND_REQUESTS[to_user]:
            FRIEND_REQUESTS[to_user].append(current_user)
            write_data(data)
            flash(f"Friend request sent to {to_user}!", "success")

    return redirect(url_for("home.home"))

@friends_bp.route("/accept_request/<from_user>")
def accept_request(from_user):
    current_user = session.get("username")
    if not current_user:
        return redirect(url_for("auth.login"))

    data = read_data()
    FRIENDS = data.setdefault("FRIENDS", {})
    FRIEND_REQUESTS = data.setdefault("FRIEND_REQUESTS", {})

    FRIENDS.setdefault(current_user, [])
    FRIENDS.setdefault(from_user, [])

    if from_user in FRIEND_REQUESTS.get(current_user, []):
        FRIEND_REQUESTS[current_user].remove(from_user)
        if from_user not in FRIENDS[current_user]:
            FRIENDS[current_user].append(from_user)
        if current_user not in FRIENDS[from_user]:
            FRIENDS[from_user].append(current_user)
        write_data(data)
        flash(f"You are now friends with {from_user}!", "success")
    else:
        flash("No such friend request.", "danger")

    return redirect(url_for("home.home"))

@friends_bp.route("/reject_request/<from_user>")
def reject_request(from_user):
    current_user = session.get("username")
    if not current_user:
        return redirect(url_for("auth.login"))

    data = read_data()
    FRIEND_REQUESTS = data.setdefault("FRIEND_REQUESTS", {})

    if from_user in FRIEND_REQUESTS.get(current_user, []):
        FRIEND_REQUESTS[current_user].remove(from_user)
        write_data(data)
        flash(f"Friend request from {from_user} rejected.", "info")

    return redirect(url_for("home.home"))
