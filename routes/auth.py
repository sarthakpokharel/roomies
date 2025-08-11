from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import json
import os

auth_bp = Blueprint("auth", __name__, url_prefix="")

DATA_FILE = "data.json"

def read_data():
    if not os.path.exists(DATA_FILE):
        return {"USERS": {}, "FRIENDS": {}, "FRIEND_REQUESTS": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def write_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    data = read_data()
    USERS = data.get("USERS", {})

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in USERS and USERS[username] == password:
            session["username"] = username
            flash("Login successful!", "success")
            return redirect(url_for("home.home"))
        else:
            flash("Invalid username or password", "danger")

    return render_template("login.html")


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        data = read_data()
        USERS = data.setdefault("USERS", {})
        FRIENDS = data.setdefault("FRIENDS", {})
        FRIEND_REQUESTS = data.setdefault("FRIEND_REQUESTS", {})

        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if username in USERS:
            flash("Username already exists!", "danger")
        elif password != confirm_password:
            flash("Passwords do not match!", "danger")
        else:
            USERS[username] = password
            FRIENDS[username] = []
            FRIEND_REQUESTS[username] = []
            write_data(data)
            session["username"] = username
            flash("Signup successful! You are now logged in.", "success")
            return redirect(url_for("home.home"))

    return render_template("signup.html")


@auth_bp.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))