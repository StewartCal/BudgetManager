from flask import Flask, render_template, flash, request, redirect, url_for
import os
import json
from budget import Budget
from datetime import datetime, timedelta

"""
Routes:
1. get_budget_filename
2. autoload_budget
3. home
4. add_transaction
5. set_income
6. add_category
7. add_fund
8. add_debt
9. category_summary
10. delete_transaction
11. edit_transaction_select
12. edit_transaction_form
13. delete_debt
14. edit_debt_select
15. edit_debt_form
16. delete_fund
17. edit_fund_select
18. edit_fund_form
19. edit_category_select
20. edit_category_form
21. save_now
22. upload_budget
23. startup
24. view_transactions
25. view_categories
26. view_debts
27. view_funds
"""

app = Flask(__name__, template_folder="templates")
app.secret_key = "super_secret_key"
ACTIVE_FILE = None
budget = None

# === Directory setup ===
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


# === 1. Budget path helper ===
def get_budget_filename(year, month):
    return os.path.join(DATA_DIR, f"budget_{year}_{month:02}.json")


# === 2. Autoload and rollover ===
def autoload_budget():
    """
    Load current month if present.
    If missing, roll over last month into a new file; THEN reload from disk.
    If nothing exists, create fresh current month; THEN reload from disk.
    """
    global budget, ACTIVE_FILE

    now = datetime.now()
    current_name = get_budget_filename(now.year, now.month)

    # Case 1: current month exists
    if os.path.exists(current_name):
        budget = Budget.load_from_file(current_name)
        ACTIVE_FILE = current_name
        return

    # Case 2: try last month
    first_of_month = now.replace(day=1)
    last_month_end = first_of_month - timedelta(days=1)
    prev_name = get_budget_filename(last_month_end.year, last_month_end.month)

    if os.path.exists(prev_name):
        prev = Budget.load_from_file(prev_name)
        rolled = Budget.rollover(prev)
        rolled.save_to_file(current_name)
        budget = Budget.load_from_file(current_name)
        ACTIVE_FILE = current_name
        return

    # Case 3: nothing found — create fresh
    empty = Budget()
    empty.save_to_file(current_name)
    budget = Budget.load_from_file(current_name)
    ACTIVE_FILE = current_name


# === 3. Routes ===

@app.route("/")
def home():
    global budget, ACTIVE_FILE
    if budget is None or ACTIVE_FILE is None:
        autoload_budget()
        if budget is None or ACTIVE_FILE is None:
            return redirect(url_for("startup"))

    total_spent = budget.get_total_spent()
    remaining = budget.get_remaining_budget()
    summary = budget.get_summary_by_category()
    debts = budget.get_debts()
    funds = budget.get_sinking_funds()
    income = budget.get_monthly_income()

    categories = []
    for cat in budget.get_categories():
        spent = cat.get_spent_amount(budget.get_transactions())
        limit = cat.get_budget_limit()
        cat_remaining = limit - spent
        categories.append({
            "name": cat.get_name(),
            "spent": spent,
            "limit": limit,
            "remaining": cat_remaining
        })

    category_names = [c["name"] for c in categories]
    category_spent = [c["spent"] for c in categories]

    return render_template(
        "home.html",
        total_spent=total_spent,
        remaining=remaining,
        summary=summary,
        debts=debts,
        funds=funds,
        transactions=budget.get_transactions(),
        categories=categories,
        current_file=ACTIVE_FILE,
        budget_loaded=True,
        income=income,
        category_names=category_names,
        category_spent=category_spent
    )


@app.route("/add-transaction", methods=["GET", "POST"])
def add_transaction():
    if request.method == "POST":
        amount = float(request.form["amount"])
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]
        budget.add_transaction(amount, category, description, date)
        return redirect(url_for("home"))
    return render_template("add_transaction.html", categories=budget.get_categories())


@app.route("/set-income", methods=["GET", "POST"])
def set_income():
    if request.method == "POST":
        income = float(request.form["income"])
        budget.set_monthly_income(income)
        return redirect(url_for("home"))
    return render_template("set_income.html", current_income=budget.get_monthly_income())


@app.route("/add-category", methods=["GET", "POST"])
def add_category():
    if request.method == "POST":
        name = request.form["name"]
        limit = float(request.form["limit"])
        budget.add_category(name, limit)
        return redirect(url_for("home"))
    return render_template("add_category.html")


@app.route("/add-fund", methods=["GET", "POST"])
def add_fund():
    if request.method == "POST":
        name = request.form["name"]
        goal = float(request.form["goal"])
        amount = float(request.form["amount"])
        budget.add_sinking_fund(name, goal, amount)
        return redirect(url_for("home"))
    return render_template("add_fund.html")


@app.route("/add-debt", methods=["GET", "POST"])
def add_debt():
    if request.method == "POST":
        name = request.form["name"]
        total = float(request.form["total"])
        paid = float(request.form["paid"])
        budget.add_debt(name, total, paid)
        return redirect(url_for("home"))
    return render_template("add_debt.html")


@app.route("/category-summary", methods=["GET", "POST"])
def category_summary():
    if request.method == "POST":
        category = request.form["category"]
        summary = budget.get_summary_by_category(category)
        return render_template("category_summary.html", summary=summary)
    return render_template("category_form.html", categories=budget.get_categories())


@app.route("/delete-transaction", methods=["GET", "POST"])
def delete_transaction():
    if request.method == "POST":
        name = request.form["description"]
        budget.delete_transaction_by_name(name)
        return redirect(url_for("home"))
    choices = [t.get_description() for t in budget.get_transactions()]
    return render_template("delete_transaction.html", choices=choices)


@app.route("/edit-transaction", methods=["GET", "POST"])
def edit_transaction_select():
    if request.method == "POST":
        return redirect(url_for("edit_transaction_form", description=request.form["description"]))
    choices = [t.get_description() for t in budget.get_transactions()]
    return render_template("edit_transaction_select.html", choices=choices)


@app.route("/edit-transaction/<description>", methods=["GET", "POST"])
def edit_transaction_form(description):
    transaction = budget.get_transaction_by_name(description)
    if not transaction:
        return redirect(url_for("edit_transaction_select"))
    if request.method == "POST":
        transaction.set_amount(float(request.form["amount"]))
        transaction.set_category(request.form["category"])
        transaction.set_description(request.form["description"])
        transaction.set_date(request.form["date"])
        return redirect(url_for("home"))
    categories = budget.get_categories()
    return render_template("edit_transaction_form.html", transaction=transaction, categories=categories)


@app.route("/delete-debt", methods=["GET", "POST"])
def delete_debt():
    if request.method == "POST":
        name = request.form["name"]
        budget.delete_debt_by_name(name)
        return redirect(url_for("home"))
    choices = [d.get_name() for d in budget.get_debts()]
    return render_template("delete_debt.html", choices=choices)


@app.route("/edit-debt", methods=["GET", "POST"])
def edit_debt_select():
    if request.method == "POST":
        return redirect(url_for("edit_debt_form", name=request.form["name"]))
    choices = [d.get_name() for d in budget.get_debts()]
    return render_template("edit_debt_select.html", choices=choices)


@app.route("/edit-debt/<name>", methods=["GET", "POST"])
def edit_debt_form(name):
    debt = budget.get_debt_by_name(name)
    if not debt:
        return redirect(url_for("edit_debt_select"))
    if request.method == "POST":
        debt.set_total_amount(float(request.form["total"]))
        debt.set_amount_paid(float(request.form["paid"]))
        return redirect(url_for("home"))
    return render_template("edit_debt_form.html", debt=debt)


@app.route("/delete-fund", methods=["GET", "POST"])
def delete_fund():
    if request.method == "POST":
        name = request.form["name"]
        budget.delete_sinking_fund_by_name(name)
        return redirect(url_for("home"))
    choices = [f.get_name() for f in budget.get_sinking_funds()]
    return render_template("delete_fund.html", choices=choices)


@app.route("/edit-fund", methods=["GET", "POST"])
def edit_fund_select():
    if request.method == "POST":
        return redirect(url_for("edit_fund_form", name=request.form["name"]))
    choices = [f.get_name() for f in budget.get_sinking_funds()]
    return render_template("edit_fund_select.html", choices=choices)


@app.route("/edit-fund/<name>", methods=["GET", "POST"])
def edit_fund_form(name):
    fund = budget.get_sinking_fund_by_name(name)
    if not fund:
        return redirect(url_for("edit_fund_select"))
    if request.method == "POST":
        fund.set_goal_amount(float(request.form["goal"]))
        fund.set_current_amount(float(request.form["amount"]))
        return redirect(url_for("home"))
    return render_template("edit_fund_form.html", fund=fund)


@app.route("/edit-category", methods=["GET", "POST"])
def edit_category_select():
    if request.method == "POST":
        return redirect(url_for("edit_category_form", name=request.form["category"]))
    categories = budget.get_categories()
    return render_template("edit_category_select.html", categories=categories)


@app.route("/edit-category/<name>", methods=["GET", "POST"])
def edit_category_form(name):
    category = budget.get_category_by_name(name)
    if not category:
        return redirect(url_for("edit_category_select"))
    if request.method == "POST":
        new_limit = float(request.form["limit"])
        category.set_budget_limit(new_limit)
        return redirect(url_for("home"))
    return render_template("edit_category_form.html", category=category)


@app.route("/save", methods=["POST"])
def save_now():
    global ACTIVE_FILE
    ACTIVE_FILE = get_budget_filename(datetime.now().year, datetime.now().month)
    budget.save_to_file(ACTIVE_FILE)
    flash("Budget saved successfully!")
    return redirect(url_for("home"))


@app.route("/upload", methods=["POST"])
def upload_budget():
    global budget, ACTIVE_FILE
    ACTIVE_FILE = get_budget_filename(datetime.now().year, datetime.now().month)
    file = request.files["file"]
    file.save(ACTIVE_FILE)
    with open(ACTIVE_FILE, "r") as f:
        data = json.load(f)
    budget = Budget.from_dict(data)
    flash(f"Loaded budget for {datetime.now().year}-{datetime.now().month:02}")
    return redirect(url_for("home"))


@app.route("/start", methods=["GET", "POST"])
def startup():
    global budget, ACTIVE_FILE
    if request.method == "POST":
        uploaded_file = request.files.get("file")
        if not uploaded_file or uploaded_file.filename == "":
            flash("No file uploaded.")
            return redirect(url_for("startup"))
        if not uploaded_file.filename.endswith(".json"):
            flash("Only .json files are supported.")
            return redirect(url_for("startup"))
        saved_name = os.path.join(DATA_DIR, os.path.basename(uploaded_file.filename))
        uploaded_file.save(saved_name)
        try:
            loaded_budget = Budget.load_from_file(saved_name)
        except Exception as e:
            flash(f"Failed to load '{saved_name}': {e}")
            return redirect(url_for("startup"))
        budget = loaded_budget
        ACTIVE_FILE = saved_name
        flash(f"Loaded budget from {saved_name}")
        return redirect(url_for("home"))
    return render_template("startup.html")


@app.route("/transactions")
def view_transactions():
    return render_template("transactions.html", transactions=budget.get_transactions())


@app.route("/categories")
def view_categories():
    categories = []
    for cat in budget.get_categories():
        spent = cat.get_spent_amount(budget.get_transactions())
        limit = cat.get_budget_limit()
        remaining = limit - spent
        categories.append({
            "name": cat.get_name(),
            "limit": limit,
            "spent": spent,
            "remaining": remaining
        })
    return render_template("categories.html", categories=categories)


@app.route("/debts")
def view_debts():
    debts = []
    for d in budget.get_debts():
        total = d.get_total_amount()
        paid = d.get_amount_paid()
        remaining = total - paid
        debts.append({
            "name": d.get_name(),
            "total": total,
            "paid": paid,
            "remaining": remaining
        })
    return render_template("debts.html", debts=debts)


@app.route("/funds")
def view_funds():
    funds = []
    for f in budget.get_sinking_funds():
        funds.append({
            "name": f.get_name(),
            "goal": f.get_goal_amount(),
            "saved": f.get_current_amount(),
            "percent": f.get_percent_saved()
        })
    return render_template("funds.html", funds=funds)
