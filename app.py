# app.py — BizPulse 2.0 Web Server

from flask import Flask, render_template, request, redirect, url_for, session
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "bizpulse-naija-2025-eko-ile"

app.jinja_env.globals.update(enumerate=enumerate)

DATA_DIR = "data"

BUSINESS_TYPES = {
    "sole": "Sole Proprietorship",
    "partnership": "Partnership",
    "ltd": "Private Limited Company (Ltd)",
    "plc": "Public Limited Company (PLC)",
    "cooperative": "Cooperative Society",
    "ngo": "NGO / Non-Profit"
}

def get_data_path(filename):
    biz_type = session.get("biz_type", "sole")
    folder = os.path.join(DATA_DIR, biz_type)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)

def load_data(filename):
    path = get_data_path(filename)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return []

def save_data(filename, data):
    path = get_data_path(filename)
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

# ── AUTH ROUTES ───────────────────────────────────────────

@app.route("/", methods=["GET", "POST"])
def wole():
    if request.method == "POST":
        biz_name = request.form.get("biz_name")
        biz_type = request.form.get("biz_type")
        owner = request.form.get("owner")
        session["biz_name"] = biz_name
        session["biz_type"] = biz_type
        session["owner"] = owner
        session["biz_label"] = BUSINESS_TYPES.get(biz_type, "Business")
        return redirect(url_for("ile"))
    return render_template("wole.html", business_types=BUSINESS_TYPES)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("wole"))

# ── DASHBOARD ─────────────────────────────────────────────

@app.route("/dashboard")
def ile():
    if "biz_type" not in session:
        return redirect(url_for("wole"))

    transactions = load_data("finance.json")
    items = load_data("inventory.json")
    people = load_data("people.json")
    tasks = load_data("tasks.json")

    total_income = sum(t["amount"] for t in transactions if t["type"] == "income")
    total_expense = sum(t["amount"] for t in transactions if t["type"] == "expense")
    balance = total_income - total_expense

    low_stock = [i for i in items if i["quantity"] <= i["low_stock_threshold"]]
    active_people = [p for p in people if p["status"] == "active"]

    today = datetime.now().strftime("%Y-%m-%d")
    pending_tasks = [t for t in tasks if t["status"] == "pending"]
    overdue_tasks = [t for t in tasks if t["status"] == "pending" and t["due_date"] < today]

    score = 0
    if balance >= 0: score += 1
    if not low_stock: score += 1
    if len(active_people) > 0: score += 1
    if len(overdue_tasks) == 0: score += 1
    health = int((score / 4) * 100)

    biz_type = session.get("biz_type")

    # Special labels per business type
    people_label = "Members" if biz_type in ["cooperative", "ngo"] else "Employees"
    income_label = "Surplus" if biz_type == "cooperative" else "Donations" if biz_type == "ngo" else "Income"
    profit_label = "Surplus" if biz_type == "cooperative" else "Net Balance"

    return render_template("ile.html",
        balance=balance,
        total_income=total_income,
        total_expense=total_expense,
        total_items=len(items),
        low_stock_count=len(low_stock),
        total_people=len(active_people),
        pending_tasks=len(pending_tasks),
        overdue_tasks=len(overdue_tasks),
        health=health,
        people_label=people_label,
        income_label=income_label,
        profit_label=profit_label,
        biz_type=biz_type
    )

# ── FINANCE ROUTES ────────────────────────────────────────

@app.route("/finance")
def finance():
    if "biz_type" not in session:
        return redirect(url_for("wole"))
    transactions = load_data("finance.json")
    total_income = sum(t["amount"] for t in transactions if t["type"] == "income")
    total_expense = sum(t["amount"] for t in transactions if t["type"] == "expense")
    balance = total_income - total_expense
    biz_type = session.get("biz_type")
    income_label = "Surplus" if biz_type == "cooperative" else "Donation" if biz_type == "ngo" else "Income"
    return render_template("owo.html",
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        income_label=income_label,
        biz_type=biz_type
    )

@app.route("/finance/add", methods=["POST"])
def finance_add():
    transactions = load_data("finance.json")
    transaction = {
        "type": request.form["type"],
        "amount": int(request.form["amount"]),
        "note": request.form["note"],
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    transactions.append(transaction)
    save_data("finance.json", transactions)
    return redirect(url_for("finance"))

@app.route("/finance/delete/<int:index>")
def finance_delete(index):
    transactions = load_data("finance.json")
    transactions.pop(index)
    save_data("finance.json", transactions)
    return redirect(url_for("finance"))

# ── INVENTORY ROUTES ──────────────────────────────────────

@app.route("/inventory")
def inventory():
    if "biz_type" not in session:
        return redirect(url_for("wole"))
    items = load_data("inventory.json")
    total_value = sum(i["quantity"] * i["price"] for i in items)
    low_stock = [i for i in items if i["quantity"] <= i["low_stock_threshold"]]
    biz_type = session.get("biz_type")
    inventory_label = "Resources" if biz_type == "ngo" else "Stock" if biz_type == "cooperative" else "Products"
    return render_template("kasuwa.html",
        items=items,
        total_value=total_value,
        low_stock_count=len(low_stock),
        inventory_label=inventory_label,
        biz_type=biz_type
    )

@app.route("/inventory/add", methods=["POST"])
def inventory_add():
    items = load_data("inventory.json")
    item = {
        "name": request.form["name"],
        "quantity": int(request.form["quantity"]),
        "price": int(request.form["price"]),
        "low_stock_threshold": int(request.form["threshold"]),
        "date_added": datetime.now().strftime("%Y-%m-%d")
    }
    items.append(item)
    save_data("inventory.json", items)
    return redirect(url_for("inventory"))

@app.route("/inventory/delete/<int:index>")
def inventory_delete(index):
    items = load_data("inventory.json")
    items.pop(index)
    save_data("inventory.json", items)
    return redirect(url_for("inventory"))

# ── PEOPLE ROUTES ─────────────────────────────────────────

@app.route("/people")
def people():
    if "biz_type" not in session:
        return redirect(url_for("wole"))
    people_list = load_data("people.json")
    active = [p for p in people_list if p["status"] == "active"]
    total_payroll = sum(p["salary"] for p in active)
    biz_type = session.get("biz_type")
    people_label = "Members" if biz_type in ["cooperative", "ngo"] else "Employees"
    salary_label = "Shares" if biz_type == "cooperative" else "Stipend" if biz_type == "ngo" else "Salary"
    return render_template("mutane.html",
        people=people_list,
        total_payroll=total_payroll,
        people_label=people_label,
        salary_label=salary_label,
        biz_type=biz_type
    )

@app.route("/people/add", methods=["POST"])
def people_add():
    people_list = load_data("people.json")
    person = {
        "name": request.form["name"],
        "role": request.form["role"],
        "phone": request.form["phone"],
        "salary": int(request.form["salary"] or 0),
        "status": "active",
        "date_joined": datetime.now().strftime("%Y-%m-%d")
    }
    people_list.append(person)
    save_data("people.json", people_list)
    return redirect(url_for("people"))

@app.route("/people/delete/<int:index>")
def people_delete(index):
    people_list = load_data("people.json")
    people_list.pop(index)
    save_data("people.json", people_list)
    return redirect(url_for("people"))

# ── TASK ROUTES ───────────────────────────────────────────

@app.route("/tasks")
def tasks():
    if "biz_type" not in session:
        return redirect(url_for("wole"))
    tasks_list = load_data("tasks.json")
    today = datetime.now().strftime("%Y-%m-%d")
    overdue = [t for t in tasks_list if t["status"] == "pending" and t["due_date"] < today]
    return render_template("aiki.html",
        tasks=tasks_list,
        overdue_count=len(overdue),
        today=today,
        biz_type=session.get("biz_type")
    )

@app.route("/tasks/add", methods=["POST"])
def tasks_add():
    tasks_list = load_data("tasks.json")
    task = {
        "title": request.form["title"],
        "description": request.form.get("description", ""),
        "assigned_to": request.form["assigned_to"],
        "due_date": request.form["due_date"],
        "priority": request.form["priority"],
        "status": "pending",
        "date_created": datetime.now().strftime("%Y-%m-%d")
    }
    tasks_list.append(task)
    save_data("tasks.json", tasks_list)
    return redirect(url_for("tasks"))

@app.route("/tasks/done/<int:index>")
def tasks_done(index):
    tasks_list = load_data("tasks.json")
    tasks_list[index]["status"] = "done"
    save_data("tasks.json", tasks_list)
    return redirect(url_for("tasks"))

@app.route("/tasks/delete/<int:index>")
def tasks_delete(index):
    tasks_list = load_data("tasks.json")
    tasks_list.pop(index)
    save_data("tasks.json", tasks_list)
    return redirect(url_for("tasks"))

if __name__ == "__main__":
    app.run(debug=True)