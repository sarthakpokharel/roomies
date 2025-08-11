from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import json
import os
import uuid

bills_bp = Blueprint("bills", __name__, url_prefix="/bills")

DATA_FILE = "data.json"

def read_data():
    if not os.path.exists(DATA_FILE):
        return {"USERS": {}, "FRIENDS": {}, "BILLS": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def write_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def generate_id():
    return str(uuid.uuid4())

@bills_bp.route("", methods=["GET", "POST"])
def bills():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    data = read_data()
    username = session["username"]
    FRIENDS = data.get("FRIENDS", {})
    BILLS = data.setdefault("BILLS", {})
    user_bills = BILLS.get(username, [])

    if request.method == "POST":
        description = request.form.get("description")
        try:
            amount = float(request.form.get("amount", 0))
        except (TypeError, ValueError):
            amount = 0
        participants = request.form.getlist("participants")

        if not description or amount <= 0 or not participants:
            flash("Please fill all bill details correctly.", "danger")
        else:
            bill = {
                "id": generate_id(),
                "description": description,
                "amount": amount,
                "participants": participants,
                "paid_by": username
            }
            user_bills.append(bill)
            BILLS[username] = user_bills
            write_data(data)
            flash("Bill added successfully!", "success")
            return redirect(url_for("bills.bills"))

    friends = FRIENDS.get(username, [])
    return render_template("bills.html", username=username, bills=user_bills, friends=friends)
